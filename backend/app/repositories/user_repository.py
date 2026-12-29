from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import RefreshToken, User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    def get_by_id(self, user_id: int) -> User | None:
        return self._session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self._session.scalar(select(User).where(User.email == email.lower()))

    def get_by_phone(self, phone: str) -> User | None:
        return self._session.scalar(select(User).where(User.phone == phone))

    def add(self, user: User) -> User:
        self._session.add(user)
        self._session.flush()
        return user

    def save_refresh_token(self, token: RefreshToken) -> None:
        self._session.add(token)
        self._session.flush()

    def get_refresh_token(self, token_hash: str) -> RefreshToken | None:
        return self._session.scalar(select(RefreshToken).where(RefreshToken.token_hash == token_hash))

    def revoke_refresh_token(self, token: RefreshToken) -> None:
        from datetime import datetime, timezone
        token.revoked_at = datetime.now(timezone.utc)
        self._session.flush()
