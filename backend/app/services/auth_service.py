from datetime import datetime, timedelta, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from app.models import RefreshToken, User
from app.repositories.user_repository import UserRepository


class AuthError(Exception):
    def __init__(self, status_code: int, code: str, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message


class AuthService:
    def __init__(self, session: Session):
        self.session = session
        self.repo = UserRepository(session)

    def register(self, full_name: str, email: str, phone: str | None, password: str) -> tuple[User, str, str]:
        normalized_email = email.lower()
        if self.repo.get_by_email(normalized_email):
            raise AuthError(409, "AUTH_EMAIL_EXISTS", "Email is already registered")
        if phone and self.repo.get_by_phone(phone):
            raise AuthError(409, "AUTH_PHONE_EXISTS", "Phone number is already registered")

        user = User(
            full_name=full_name,
            email=normalized_email,
            phone=phone,
            password_hash=hash_password(password),
            role="CITIZEN",
            is_active=True,
        )
        try:
            self.repo.add(user)
            self.session.commit()
            self.session.refresh(user)
        except IntegrityError:
            self.session.rollback()
            raise AuthError(409, "AUTH_CONFLICT", "Account details are already in use")
        return self._issue_tokens(user)

    def login(self, email: str, password: str) -> tuple[User, str, str]:
        user = self.repo.get_by_email(email.lower())
        if user is None or not user.is_active or not verify_password(password, user.password_hash):
            raise AuthError(401, "AUTH_INVALID_CREDENTIALS", "Email or password is incorrect")
        return self._issue_tokens(user)

    def refresh(self, raw_refresh_token: str) -> tuple[User, str, str]:
        token_hash = hash_refresh_token(raw_refresh_token)
        stored = self.repo.get_refresh_token(token_hash)
        now = datetime.now(timezone.utc)
        expires_at = stored.expires_at if stored else None
        if stored is None or stored.revoked_at is not None:
            raise AuthError(401, "AUTH_REFRESH_INVALID", "Refresh token is invalid")
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at <= now:
            raise AuthError(401, "AUTH_REFRESH_EXPIRED", "Refresh token has expired")

        user = self.repo.get_by_id(stored.user_id)
        if user is None or not user.is_active:
            raise AuthError(401, "AUTH_ACCOUNT_INACTIVE", "Account is inactive")
        self.repo.revoke_refresh_token(stored)
        self.session.commit()
        return self._issue_tokens(user)

    def logout(self, raw_refresh_token: str) -> None:
        stored = self.repo.get_refresh_token(hash_refresh_token(raw_refresh_token))
        if stored is not None and stored.revoked_at is None:
            self.repo.revoke_refresh_token(stored)
            self.session.commit()

    def update_profile(self, user: User, full_name: str | None, phone: str | None) -> User:
        if full_name is not None:
            user.full_name = full_name
        if phone is not None:
            if phone and self.repo.get_by_phone(phone) not in (None, user):
                raise AuthError(409, "AUTH_PHONE_EXISTS", "Phone number is already in use")
            user.phone = phone or None
        try:
            self.session.commit()
            self.session.refresh(user)
            return user
        except IntegrityError:
            self.session.rollback()
            raise AuthError(409, "AUTH_CONFLICT", "Profile details are already in use")

    def change_password(self, user: User, current_password: str, new_password: str) -> None:
        if not verify_password(current_password, user.password_hash):
            raise AuthError(401, "AUTH_PASSWORD_INVALID", "Current password is incorrect")
        user.password_hash = hash_password(new_password)
        self.session.commit()

    def _issue_tokens(self, user: User) -> tuple[User, str, str]:
        raw_refresh, refresh_hash = create_refresh_token()
        token = RefreshToken(
            user_id=user.id,
            token_hash=refresh_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(days=settings.jwt_refresh_days),
        )
        self.repo.save_refresh_token(token)
        self.session.commit()
        return user, create_access_token(user.id, user.role), raw_refresh
