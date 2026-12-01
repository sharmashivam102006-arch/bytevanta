"""FastAPI dependencies.

Auth is cookie-only: ``get_current_user`` reads the HttpOnly
``access_token`` cookie. There is deliberately NO ``Authorization:
Bearer`` fallback — a cookie-or-Bearer hybrid would let a leaked
token be replayed from anywhere, so non-browser API clients use
the same cookie.
"""

from __future__ import annotations

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.services import auth_service


def get_current_user(
    request: Request, db: Session = Depends(get_db)
) -> User:
    user = auth_service.get_user_from_token(
        db, request.cookies.get(auth_service.COOKIE_NAME)
    )
    if user is None:
        raise HTTPException(
            status_code=401, detail="Not authenticated"
        )
    return user
