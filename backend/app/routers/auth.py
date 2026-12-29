from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models import User
from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    LogoutRequest,
    ProfileUpdateRequest,
    RefreshRequest,
    RegisterRequest,
    TokenPairResponse,
    UserResponse,
)
from app.services.auth_service import AuthError, AuthService


limiter = Limiter(key_func=get_remote_address)
router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])


def raise_auth_error(error: AuthError):
    from fastapi import HTTPException
    raise HTTPException(status_code=error.status_code, detail={"code": error.code, "message": error.message})


@router.post("/register", response_model=TokenPairResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Annotated[Session, Depends(get_db)]) -> TokenPairResponse:
    try:
        user, access_token, refresh_token = AuthService(db).register(
            payload.full_name, str(payload.email), payload.phone, payload.password
        )
    except AuthError as error:
        raise_auth_error(error)
    return TokenPairResponse(access_token=access_token, refresh_token=refresh_token, user=UserResponse.model_validate(user))


@router.post("/login", response_model=TokenPairResponse)
@limiter.limit("5/minute")
def login(request: Request, payload: LoginRequest, db: Annotated[Session, Depends(get_db)]) -> TokenPairResponse:
    try:
        user, access_token, refresh_token = AuthService(db).login(str(payload.email), payload.password)
    except AuthError as error:
        raise_auth_error(error)
    return TokenPairResponse(access_token=access_token, refresh_token=refresh_token, user=UserResponse.model_validate(user))


@router.post("/refresh", response_model=TokenPairResponse)
def refresh(payload: RefreshRequest, db: Annotated[Session, Depends(get_db)]) -> TokenPairResponse:
    try:
        user, access_token, refresh_token = AuthService(db).refresh(payload.refresh_token)
    except AuthError as error:
        raise_auth_error(error)
    return TokenPairResponse(access_token=access_token, refresh_token=refresh_token, user=UserResponse.model_validate(user))


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(payload: LogoutRequest, db: Annotated[Session, Depends(get_db)]) -> None:
    AuthService(db).logout(payload.refresh_token)


@router.get("/me", response_model=UserResponse)
def me(user: Annotated[User, Depends(get_current_user)]) -> UserResponse:
    return UserResponse.model_validate(user)


@router.patch("/users/me", response_model=UserResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> UserResponse:
    try:
        updated = AuthService(db).update_profile(user, payload.full_name, payload.phone)
    except AuthError as error:
        raise_auth_error(error)
    return UserResponse.model_validate(updated)


@router.post("/password/change", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    payload: ChangePasswordRequest,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> None:
    try:
        AuthService(db).change_password(user, payload.current_password, payload.new_password)
    except AuthError as error:
        raise_auth_error(error)
