from fastapi import APIRouter, Depends, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..db import get_db
from ..guests import current_guest
from ..models import ChatSession, Guest, Message, TokenUsage, ToolCall
from ..schemas import (
    SessionOut,
    SessionUsage,
    StatusOut,
    TokenTotals,
    ToolCallOut,
    ToolInfo,
    ToolLogOut,
    UsageOut,
)
from .sessions import token_totals

router = APIRouter(prefix="/api")


@router.get("/usage")
def usage(guest: Guest = Depends(current_guest), db: Session = Depends(get_db)) -> UsageOut:
    def count_by_session(model) -> dict[str, int]:
        rows = db.execute(
            select(model.session_id, func.count())
            .join(ChatSession, ChatSession.id == model.session_id)
            .where(ChatSession.guest_id == guest.id)
            .group_by(model.session_id)
        )
        return {session_id: count for session_id, count in rows}

    messages = count_by_session(Message)
    tool_calls = count_by_session(ToolCall)
    tokens = {
        row[0]: TokenTotals(input_tokens=row[1], output_tokens=row[2], total_tokens=row[3])
        for row in db.execute(
            select(
                TokenUsage.session_id,
                func.sum(TokenUsage.input_tokens),
                func.sum(TokenUsage.output_tokens),
                func.sum(TokenUsage.total_tokens),
            )
            .where(TokenUsage.guest_id == guest.id)
            .group_by(TokenUsage.session_id)
        )
    }
    none = TokenTotals(input_tokens=0, output_tokens=0, total_tokens=0)
    sessions = db.scalars(
        select(ChatSession)
        .where(ChatSession.guest_id == guest.id)
        .order_by(ChatSession.updated_at.desc())
    ).all()
    return UsageOut(
        session_count=len(sessions),
        message_count=sum(messages.values()),
        tool_call_count=sum(tool_calls.values()),
        ai_call_count=db.scalar(
            select(func.count()).select_from(TokenUsage).where(TokenUsage.guest_id == guest.id)
        ),
        tokens=token_totals(db, TokenUsage.guest_id == guest.id),
        # Records of deleted chats have no session.
        deleted_session_tokens=tokens.get(None, none).total_tokens,
        sessions=[
            SessionUsage(
                **SessionOut.model_validate(session).model_dump(),
                **tokens.get(session.id, none).model_dump(),
                message_count=messages.get(session.id, 0),
                tool_call_count=tool_calls.get(session.id, 0),
            )
            for session in sessions
        ],
    )


@router.get("/tool-calls")
def tool_calls(
    guest: Guest = Depends(current_guest), db: Session = Depends(get_db)
) -> list[ToolLogOut]:
    """The guest's 100 newest tool calls."""
    rows = db.execute(
        select(ToolCall, ChatSession.title)
        .join(ChatSession, ChatSession.id == ToolCall.session_id)
        .where(ChatSession.guest_id == guest.id)
        .order_by(ToolCall.id.desc())
        .limit(100)
    )
    return [
        ToolLogOut(**ToolCallOut.model_validate(call).model_dump(), session_title=title)
        for call, title in rows
    ]


@router.get("/status")
def status(request: Request) -> StatusOut:
    state = request.app.state
    return StatusOut(
        ai_configured=state.ai is not None,
        model=state.settings.gemini_model,
        mcp_connected=state.mcp.connected,
        tools=[ToolInfo(name=t.name, description=t.description) for t in state.mcp.tools],
    )
