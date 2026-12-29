from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import AuditLog, Department, IssueCategory, User, Ward
from app.repositories.base import BaseRepository


class AdminRepository(BaseRepository[object]):
    def __init__(self, session: Session):
        super().__init__(session)

    def list_users(self, page: int, page_size: int, role: str | None, active: bool | None) -> tuple[list[User], int]:
        query = select(User)
        count_query = select(func.count()).select_from(User)
        if role:
            query = query.where(User.role == role)
            count_query = count_query.where(User.role == role)
        if active is not None:
            query = query.where(User.is_active == active)
            count_query = count_query.where(User.is_active == active)
        total = self._session.scalar(count_query) or 0
        items = list(self._session.scalars(query.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size)))
        return items, total

    def get_user(self, user_id: int) -> User | None:
        return self._session.get(User, user_id)

    def get_user_by_email(self, email: str) -> User | None:
        return self._session.scalar(select(User).where(User.email == email.lower()))

    def add(self, entity) -> object:
        self._session.add(entity)
        self._session.flush()
        return entity

    def list_departments(self, page: int, page_size: int) -> tuple[list[Department], int]:
        total = self._session.scalar(select(func.count()).select_from(Department)) or 0
        items = list(self._session.scalars(select(Department).order_by(Department.name).offset((page - 1) * page_size).limit(page_size)))
        return items, total

    def get_department(self, department_id: int) -> Department | None:
        return self._session.get(Department, department_id)

    def list_wards(self, page: int, page_size: int) -> tuple[list[Ward], int]:
        total = self._session.scalar(select(func.count()).select_from(Ward)) or 0
        items = list(self._session.scalars(select(Ward).order_by(Ward.ward_no).offset((page - 1) * page_size).limit(page_size)))
        return items, total

    def get_ward(self, ward_id: int) -> Ward | None:
        return self._session.get(Ward, ward_id)

    def list_categories(self, page: int, page_size: int) -> tuple[list[IssueCategory], int]:
        total = self._session.scalar(select(func.count()).select_from(IssueCategory)) or 0
        items = list(self._session.scalars(select(IssueCategory).order_by(IssueCategory.id).offset((page - 1) * page_size).limit(page_size)))
        return items, total

    def get_category(self, category_id: int) -> IssueCategory | None:
        return self._session.get(IssueCategory, category_id)

    def add_audit(self, admin_id: int | None, action: str, entity: str, entity_id: int | None, details: str | None) -> AuditLog:
        audit = AuditLog(user_id=admin_id, action=action, entity=entity, entity_id=entity_id, details=details)
        self._session.add(audit)
        self._session.flush()
        return audit

    def list_audit(self, page: int, page_size: int) -> tuple[list[AuditLog], int]:
        total = self._session.scalar(select(func.count()).select_from(AuditLog)) or 0
        items = list(self._session.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).offset((page - 1) * page_size).limit(page_size)))
        return items, total
