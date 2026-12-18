from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..db import get_db
from ..errors import ApiError
from ..guests import COOKIE_MAX_AGE, COOKIE_NAME, create_guest, current_guest, find_guest
from ..models import ChatSession, Guest, TokenUsage
from ..schemas import GuestOut, SessionDetail, SessionOut, SessionRename, TokenTotals

router = APIRouter(prefix="/api")


def owned_session(
    session_id: str, guest: Guest = Depends(current_guest), db: Session = Depends(get_db)
) -> ChatSession:
    session = db.get(ChatSession, session_id)
    if session is None or session.guest_id != guest.id:
        raise ApiError(404, "session_not_found", "This chat does not exist.")
    return session


def token_totals(db: Session, *where) -> TokenTotals:
    row = db.execute(
        select(
            func.coalesce(func.sum(TokenUsage.input_tokens), 0),
            func.coalesce(func.sum(TokenUsage.output_tokens), 0),
            func.coalesce(func.sum(TokenUsage.total_tokens), 0),
        ).where(*where)
    ).one()
    return TokenTotals(input_tokens=row[0], output_tokens=row[1], total_tokens=row[2])


@router.post("/guest")
def start_guest(request: Request, response: Response, db: Session = Depends(get_db)) -> GuestOut:
    guest = find_guest(request, db)
    if guest is None:
        guest, token = create_guest(db)
        response.set_cookie(
            COOKIE_NAME,
            token,
            max_age=COOKIE_MAX_AGE,
            httponly=True,
            samesite="lax",
            secure=request.app.state.settings.cookie_secure,
        )
    return guest


@router.get("/sessions")
def list_sessions(
    guest: Guest = Depends(current_guest), db: Session = Depends(get_db)
) -> list[SessionOut]:
    return db.scalars(
        select(ChatSession)
        .where(ChatSession.guest_id == guest.id)
        .order_by(ChatSession.updated_at.desc())
    ).all()


@router.post("/sessions", status_code=201)
def create_session(
    guest: Guest = Depends(current_guest), db: Session = Depends(get_db)
) -> SessionOut:
    session = ChatSession(guest_id=guest.id)
    db.add(session)
    db.commit()
    return session


@router.get("/sessions/{session_id}")
def get_session(
    session: ChatSession = Depends(owned_session), db: Session = Depends(get_db)
) -> SessionDetail:
    return SessionDetail(
        **SessionOut.model_validate(session).model_dump(),
        messages=session.messages,
        tool_calls=session.tool_calls,
        tokens=token_totals(db, TokenUsage.session_id == session.id),
    )


@router.patch("/sessions/{session_id}")
def rename_session(
    body: SessionRename,
    session: ChatSession = Depends(owned_session),
    db: Session = Depends(get_db),
) -> SessionOut:
    session.title = body.title
    db.commit()
    return session


@router.delete("/sessions/{session_id}", status_code=204)
def delete_session(
    request: Request,
    session: ChatSession = Depends(owned_session),
    db: Session = Depends(get_db),
) -> None:
    if session.id in request.app.state.busy_sessions:
        raise ApiError(409, "session_busy", "Wait for the reply to finish, then delete this chat.")
    db.delete(session)
    db.commit()
