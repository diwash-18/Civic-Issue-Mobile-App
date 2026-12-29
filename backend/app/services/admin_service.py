from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models import Department, IssueCategory, User, Ward
from app.repositories.admin_repository import AdminRepository


class AdminError(Exception):
    def __init__(self, status_code: int, code: str, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message


class AdminService:
    def __init__(self, session: Session):
        self.session = session
        self.repo = AdminRepository(session)

    def require_admin(self, user: User) -> None:
        if user.role != "ADMIN":
            raise AdminError(403, "ADMIN_ONLY", "Only admins can manage master data")

    def create_user(self, admin: User, data) -> User:
        self.require_admin(admin)
        if self.repo.get_user_by_email(str(data.email)):
            raise AdminError(409, "ADMIN_EMAIL_EXISTS", "Email is already registered")
        user = User(
            full_name=data.full_name.strip(),
            email=str(data.email).lower(),
            phone=data.phone,
            password_hash=hash_password(data.password),
            role=data.role,
            ward_id=data.ward_id,
            department_id=data.department_id,
            is_active=True,
            created_at=datetime.now(timezone.utc),
        )
        try:
            self.repo.add(user)
            self.repo.add_audit(admin.id, "CREATE", "USER", None, f"Created {user.email}")
            self.session.commit()
            self.session.refresh(user)
            return user
        except IntegrityError:
            self.session.rollback()
            raise AdminError(409, "ADMIN_CONFLICT", "User details conflict with an existing record")

    def update_user(self, admin: User, user_id: int, data) -> User:
        self.require_admin(admin)
        user = self.repo.get_user(user_id)
        if user is None:
            raise AdminError(404, "USER_NOT_FOUND", "User was not found")
        if data.full_name is not None:
            user.full_name = data.full_name.strip()
        if data.phone is not None:
            user.phone = data.phone or None
        if data.role is not None:
            user.role = data.role
        if data.ward_id is not None:
            user.ward_id = data.ward_id
        if data.department_id is not None:
            user.department_id = data.department_id
        if data.is_active is not None:
            user.is_active = data.is_active
        try:
            self.repo.add_audit(admin.id, "UPDATE", "USER", user.id, "Updated user details")
            self.session.commit()
            self.session.refresh(user)
            return user
        except IntegrityError:
            self.session.rollback()
            raise AdminError(409, "ADMIN_CONFLICT", "User details conflict with an existing record")

    def create_department(self, admin: User, data) -> Department:
        self.require_admin(admin)
        department = Department(name=data.name.strip(), contact=data.contact, is_active=True)
        try:
            self.repo.add(department)
            self.repo.add_audit(admin.id, "CREATE", "DEPARTMENT", None, f"Created {department.name}")
            self.session.commit()
            self.session.refresh(department)
            return department
        except IntegrityError:
            self.session.rollback()
            raise AdminError(409, "DEPARTMENT_EXISTS", "Department already exists")

    def update_department(self, admin: User, department_id: int, data) -> Department:
        self.require_admin(admin)
        department = self.repo.get_department(department_id)
        if department is None:
            raise AdminError(404, "DEPARTMENT_NOT_FOUND", "Department was not found")
        if data.name is not None:
            department.name = data.name.strip()
        if data.contact is not None:
            department.contact = data.contact or None
        if data.is_active is not None:
            department.is_active = data.is_active
        try:
            self.repo.add_audit(admin.id, "UPDATE", "DEPARTMENT", department.id, "Updated department")
            self.session.commit()
            self.session.refresh(department)
            return department
        except IntegrityError:
            self.session.rollback()
            raise AdminError(409, "DEPARTMENT_EXISTS", "Department name already exists")

    def create_ward(self, admin: User, data) -> Ward:
        self.require_admin(admin)
        ward = Ward(municipality=data.municipality, ward_no=data.ward_no, name=data.name.strip())
        try:
            self.repo.add(ward)
            self.repo.add_audit(admin.id, "CREATE", "WARD", None, f"Created ward {ward.ward_no}")
            self.session.commit()
            self.session.refresh(ward)
            return ward
        except IntegrityError:
            self.session.rollback()
            raise AdminError(409, "WARD_EXISTS", "Ward already exists")

    def update_ward(self, admin: User, ward_id: int, data) -> Ward:
        self.require_admin(admin)
        ward = self.repo.get_ward(ward_id)
        if ward is None:
            raise AdminError(404, "WARD_NOT_FOUND", "Ward was not found")
        if data.municipality is not None:
            ward.municipality = data.municipality
        if data.ward_no is not None:
            ward.ward_no = data.ward_no
        if data.name is not None:
            ward.name = data.name.strip()
        try:
            self.repo.add_audit(admin.id, "UPDATE", "WARD", ward.id, "Updated ward")
            self.session.commit()
            self.session.refresh(ward)
            return ward
        except IntegrityError:
            self.session.rollback()
            raise AdminError(409, "WARD_EXISTS", "Ward details already exist")

    def create_category(self, admin: User, data) -> IssueCategory:
        self.require_admin(admin)
        category = IssueCategory(
            name=data.name.strip(),
            severity=data.severity,
            department_id=data.department_id,
            sla_hours=data.sla_hours,
            is_active=True,
        )
        try:
            self.repo.add(category)
            self.repo.add_audit(admin.id, "CREATE", "CATEGORY", None, f"Created {category.name}")
            self.session.commit()
            self.session.refresh(category)
            return category
        except IntegrityError:
            self.session.rollback()
            raise AdminError(409, "CATEGORY_EXISTS", "Category already exists")

    def update_category(self, admin: User, category_id: int, data) -> IssueCategory:
        self.require_admin(admin)
        category = self.repo.get_category(category_id)
        if category is None:
            raise AdminError(404, "CATEGORY_NOT_FOUND", "Category was not found")
        if data.name is not None:
            category.name = data.name.strip()
        if data.severity is not None:
            category.severity = data.severity
        if data.department_id is not None:
            category.department_id = data.department_id
        if data.sla_hours is not None:
            category.sla_hours = data.sla_hours
        if data.is_active is not None:
            category.is_active = data.is_active
        try:
            self.repo.add_audit(admin.id, "UPDATE", "CATEGORY", category.id, "Updated category")
            self.session.commit()
            self.session.refresh(category)
            return category
        except IntegrityError:
            self.session.rollback()
            raise AdminError(409, "CATEGORY_EXISTS", "Category name already exists")
