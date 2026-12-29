from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class UserCreateRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=20)
    password: str = Field(min_length=8, max_length=128)
    role: Literal["CITIZEN", "OFFICER", "STAFF", "ADMIN"]
    ward_id: int | None = Field(default=None, gt=0)
    department_id: int | None = Field(default=None, gt=0)


class UserUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    role: Literal["CITIZEN", "OFFICER", "STAFF", "ADMIN"] | None = None
    ward_id: int | None = None
    department_id: int | None = None
    is_active: bool | None = None


class AdminUserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    phone: str | None
    role: str
    ward_id: int | None
    department_id: int | None
    is_active: bool
    created_at: datetime
    model_config = {"from_attributes": True}


class DepartmentCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    contact: str | None = Field(default=None, max_length=100)


class DepartmentUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    contact: str | None = Field(default=None, max_length=100)
    is_active: bool | None = None


class WardCreateRequest(BaseModel):
    municipality: str = "Chandragiri Municipality"
    ward_no: int = Field(gt=0, le=35)
    name: str = Field(min_length=2, max_length=100)


class WardUpdateRequest(BaseModel):
    municipality: str | None = Field(default=None, max_length=100)
    ward_no: int | None = Field(default=None, gt=0, le=35)
    name: str | None = Field(default=None, min_length=2, max_length=100)


class CategoryCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    severity: int = Field(ge=1, le=3)
    department_id: int | None = Field(default=None, gt=0)
    sla_hours: int | None = Field(default=None, gt=0)


class CategoryUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    severity: int | None = Field(default=None, ge=1, le=3)
    department_id: int | None = None
    sla_hours: int | None = Field(default=None, gt=0)
    is_active: bool | None = None


class AuditLogResponse(BaseModel):
    id: int
    user_id: int | None
    action: str
    entity: str
    entity_id: int | None
    details: str | None
    created_at: datetime
    model_config = {"from_attributes": True}
