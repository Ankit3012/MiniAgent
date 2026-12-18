import secrets
from hashlib import sha256

from fastapi import Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import get_db
from .errors import ApiError
from .models import Guest

COOKIE_NAME = "miniagent_guest"
COOKIE_MAX_AGE = 60 * 60 * 24 * 365


def _hash(token: str) -> str:
    return sha256(token.encode()).hexdigest()


def find_guest(request: Request, db: Session) -> Guest | None:
    token = request.cookies.get(COOKIE_NAME)
    return db.scalar(select(Guest).where(Guest.token_hash == _hash(token))) if token else None


def create_guest(db: Session) -> tuple[Guest, str]:
    token = secrets.token_urlsafe(32)
    guest = Guest(token_hash=_hash(token))
    db.add(guest)
    db.commit()
    return guest, token


def current_guest(request: Request, db: Session = Depends(get_db)) -> Guest:
    guest = find_guest(request, db)
    if guest is None:
        raise ApiError(401, "no_guest", "Your guest session was not found. Reload the page.")
    return guest
