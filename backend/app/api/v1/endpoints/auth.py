"""Auth endpoints — register / login / logout / me.

Transport: the JWT is set as an HttpOnly ``access_token`` cookie and
never appears in a response body. See ``app/core/security.py`` for
the full cookie/CSRF position.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from app.api.v1.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import AuthResponse, LoginRequest, RegisterRequest, UserPublic
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=AuthResponse, status_code=201)
def register(
    body: RegisterRequest,
    response: Response,
    db: Session = Depends(get_db),
) -> AuthResponse:
    user = auth_service.register_user(
        db,
        username=body.username,
        email=body.email,
        password=body.password,
        full_name=body.full_name,
    )
    auth_response, token = auth_service.issue_auth_response(user)
    auth_service.set_auth_cookie(response, token)
    return auth_response


@router.post("/login", response_model=AuthResponse)
def login(
    body: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> AuthResponse:
    user = auth_service.authenticate_user(
        db, request, identifier=body.identifier, password=body.password
    )
    auth_response, token = auth_service.issue_auth_response(user)
    auth_service.set_auth_cookie(response, token)
    return auth_response


@router.post("/logout")
def logout(response: Response) -> dict[str, str]:
    auth_service.clear_auth_cookie(response)
    return {"detail": "Logged out"}


@router.get("/me", response_model=UserPublic)
def me(current_user: User = Depends(get_current_user)) -> UserPublic:
    return UserPublic.model_validate(current_user)
