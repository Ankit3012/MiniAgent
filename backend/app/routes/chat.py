import logging
from collections.abc import Iterator
from contextlib import contextmanager

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..agent import Reply, ToolRun, Usage, run_agent
from ..db import get_db
from ..errors import ApiError
from ..models import DEFAULT_TITLE, ChatSession, Message, TokenUsage, ToolCall, now
from ..schemas import MessageIn, SessionDetail
from .sessions import get_session, owned_session

log = logging.getLogger("uvicorn.error")
router = APIRouter(prefix="/api/sessions/{session_id}")

TITLE_LENGTH = 48


@contextmanager
def reserve(request: Request, session: ChatSession) -> Iterator[None]:
    """Allow one reply at a time in each chat."""
    busy = request.app.state.busy_sessions
    if session.id in busy:
        raise ApiError(409, "session_busy", "Wait for the current reply to finish.")
    busy.add(session.id)
    try:
        yield
    finally:
        busy.discard(session.id)


def title_from(text: str) -> str:
    title = " ".join(text.split())
    return title if len(title) <= TITLE_LENGTH else title[: TITLE_LENGTH - 1].rstrip() + "…"


def recent_messages(db: Session, session: ChatSession, limit: int) -> list[Message]:
    newest_first = (
        select(Message)
        .where(Message.session_id == session.id)
        .order_by(Message.id.desc())
        .limit(limit)
    )
    return list(reversed(db.scalars(newest_first).all()))


async def answer(request: Request, db: Session, session: ChatSession, question: Message) -> None:
    """Get a reply to the question, saving tokens and tool calls as they happen."""
    state = request.app.state
    history = [
        {"role": m.role, "content": m.content}
        for m in recent_messages(db, session, state.settings.history_limit)
    ]
    db.commit()  # End the read, so the database is not held during the AI call.
    try:
        async for event in run_agent(
            state.ai, state.settings, history, state.mcp.tools, state.mcp.call_tool
        ):
            match event:
                case Usage():
                    db.add(
                        TokenUsage(
                            guest_id=session.guest_id,
                            session_id=session.id,
                            model=event.model,
                            input_tokens=event.input_tokens,
                            output_tokens=event.output_tokens,
                            total_tokens=event.total_tokens,
                        )
                    )
                case ToolRun():
                    db.add(
                        ToolCall(
                            session_id=session.id,
                            message_id=question.id,
                            name=event.name,
                            arguments=event.arguments,
                            result=event.result.text,
                            is_error=event.result.is_error,
                            duration_ms=event.result.duration_ms,
                        )
                    )
                case Reply():
                    db.add(Message(session_id=session.id, role="assistant", content=event.text))
                    question.error = None
                    session.updated_at = now()
            db.commit()
    except ApiError as exc:
        question.error = exc.message
        db.commit()
        raise
    except Exception as exc:
        log.exception("Chat turn failed")
        db.rollback()
        question.error = "Something went wrong while writing this reply. Try again."
        db.commit()
        raise ApiError(500, "internal_error", question.error) from exc


@router.post("/messages")
async def send_message(
    body: MessageIn,
    request: Request,
    session: ChatSession = Depends(owned_session),
    db: Session = Depends(get_db),
) -> SessionDetail:
    with reserve(request, session):
        question = Message(session_id=session.id, role="user", content=body.content)
        db.add(question)
        if session.title == DEFAULT_TITLE:
            session.title = title_from(body.content)
        session.updated_at = now()
        db.commit()
        await answer(request, db, session, question)
        db.expire_all()
        return get_session(session, db)


@router.post("/retry")
async def retry_last_message(
    request: Request,
    session: ChatSession = Depends(owned_session),
    db: Session = Depends(get_db),
) -> SessionDetail:
    """Try again when the newest message in the chat never got a reply."""
    with reserve(request, session):
        last = recent_messages(db, session, 1)
        if not last or last[0].role != "user":
            raise ApiError(409, "nothing_to_retry", "There is no unanswered message to retry.")
        await answer(request, db, session, last[0])
        db.expire_all()
        return get_session(session, db)
