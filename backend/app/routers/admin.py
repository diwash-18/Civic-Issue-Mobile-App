from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.schemas.admin import (
    AdminUserResponse,
    AuditLogResponse,
    CategoryCreateRequest,
    CategoryUpdateRequest,
    DepartmentCreateRequest,
    DepartmentUpdateRequest,
    UserCreateRequest,
    UserUpdateRequest,
    WardCreateRequest,
    WardUpdateRequest,
)
from app.schemas.reports import CategoryResponse, WardResponse
from app.schemas.officer import DepartmentResponse
from app.services.admin_service import AdminError, AdminService


router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


def raise_admin_error(error: AdminError):
    raise HTTPException(status_code=error.status_code, detail={"code": error.code, "message": error.message})


@router.get("/users")
def list_users(
    db: Annotated[Session, Depends(get_db)],
    admin=Depends(require_roles("ADMIN")),
    page: int = 1,
    page_size: int = 20,
    role: str | None = None,
    active: bool | None = None,
):
    page = max(page, 1)
    page_size = min(max(page_size, 1), 100)
    items, total = AdminService(db).repo.list_users(page, page_size, role, active)
    return {"items": [AdminUserResponse.model_validate(row) for row in items], "page": page, "page_size": page_size, "total": total}


@router.post("/users", response_model=AdminUserResponse)
def create_user(payload: UserCreateRequest, db: Annotated[Session, Depends(get_db)], admin=Depends(require_roles("ADMIN"))):
    try:
        return AdminUserResponse.model_validate(AdminService(db).create_user(admin, payload))
    except AdminError as error:
        raise_admin_error(error)


@router.patch("/users/{user_id}", response_model=AdminUserResponse)
def update_user(user_id: int, payload: UserUpdateRequest, db: Annotated[Session, Depends(get_db)], admin=Depends(require_roles("ADMIN"))):
    try:
        return AdminUserResponse.model_validate(AdminService(db).update_user(admin, user_id, payload))
    except AdminError as error:
        raise_admin_error(error)


@router.get("/departments")
def list_departments(db: Annotated[Session, Depends(get_db)], admin=Depends(require_roles("ADMIN")), page: int = 1, page_size: int = 20):
    items, total = AdminService(db).repo.list_departments(max(page, 1), min(max(page_size, 1), 100))
    return {"items": [DepartmentResponse.model_validate(row) for row in items], "page": page, "page_size": page_size, "total": total}


@router.post("/departments", response_model=DepartmentResponse)
def create_department(payload: DepartmentCreateRequest, db: Annotated[Session, Depends(get_db)], admin=Depends(require_roles("ADMIN"))):
    try:
        return DepartmentResponse.model_validate(AdminService(db).create_department(admin, payload))
    except AdminError as error:
        raise_admin_error(error)


@router.patch("/departments/{department_id}", response_model=DepartmentResponse)
def update_department(department_id: int, payload: DepartmentUpdateRequest, db: Annotated[Session, Depends(get_db)], admin=Depends(require_roles("ADMIN"))):
    try:
        return DepartmentResponse.model_validate(AdminService(db).update_department(admin, department_id, payload))
    except AdminError as error:
        raise_admin_error(error)


@router.get("/wards")
def list_wards(db: Annotated[Session, Depends(get_db)], admin=Depends(require_roles("ADMIN")), page: int = 1, page_size: int = 20):
    items, total = AdminService(db).repo.list_wards(max(page, 1), min(max(page_size, 1), 100))
    return {"items": [WardResponse.model_validate(row) for row in items], "page": page, "page_size": page_size, "total": total}


@router.post("/wards", response_model=WardResponse)
def create_ward(payload: WardCreateRequest, db: Annotated[Session, Depends(get_db)], admin=Depends(require_roles("ADMIN"))):
    try:
        return WardResponse.model_validate(AdminService(db).create_ward(admin, payload))
    except AdminError as error:
        raise_admin_error(error)


@router.patch("/wards/{ward_id}", response_model=WardResponse)
def update_ward(ward_id: int, payload: WardUpdateRequest, db: Annotated[Session, Depends(get_db)], admin=Depends(require_roles("ADMIN"))):
    try:
        return WardResponse.model_validate(AdminService(db).update_ward(admin, ward_id, payload))
    except AdminError as error:
        raise_admin_error(error)


@router.get("/categories")
def list_categories(db: Annotated[Session, Depends(get_db)], admin=Depends(require_roles("ADMIN")), page: int = 1, page_size: int = 20):
    items, total = AdminService(db).repo.list_categories(max(page, 1), min(max(page_size, 1), 100))
    return {"items": [CategoryResponse.model_validate(row) for row in items], "page": page, "page_size": page_size, "total": total}


@router.post("/categories", response_model=CategoryResponse)
def create_category(payload: CategoryCreateRequest, db: Annotated[Session, Depends(get_db)], admin=Depends(require_roles("ADMIN"))):
    try:
        return CategoryResponse.model_validate(AdminService(db).create_category(admin, payload))
    except AdminError as error:
        raise_admin_error(error)


@router.patch("/categories/{category_id}", response_model=CategoryResponse)
def update_category(category_id: int, payload: CategoryUpdateRequest, db: Annotated[Session, Depends(get_db)], admin=Depends(require_roles("ADMIN"))):
    try:
        return CategoryResponse.model_validate(AdminService(db).update_category(admin, category_id, payload))
    except AdminError as error:
        raise_admin_error(error)


@router.get("/audit")
def audit_logs(db: Annotated[Session, Depends(get_db)], admin=Depends(require_roles("ADMIN")), page: int = 1, page_size: int = 20):
    page = max(page, 1)
    page_size = min(max(page_size, 1), 100)
    items, total = AdminService(db).repo.list_audit(page, page_size)
    return {"items": [AuditLogResponse.model_validate(row) for row in items], "page": page, "page_size": page_size, "total": total}
