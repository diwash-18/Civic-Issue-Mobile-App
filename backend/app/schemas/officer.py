from pydantic import BaseModel, Field


class StatusChangeRequest(BaseModel):
    status: str = Field(min_length=2, max_length=30)
    remark: str | None = Field(default=None, max_length=2000)


class PriorityRequest(BaseModel):
    priority: str = Field(pattern="^(LOW|MEDIUM|HIGH)$")


class AssignmentRequest(BaseModel):
    department_id: int = Field(gt=0)
    staff_id: int | None = Field(default=None, gt=0)
    note: str | None = Field(default=None, max_length=2000)


class DepartmentResponse(BaseModel):
    id: int
    name: str
    contact: str | None
    is_active: bool
    model_config = {"from_attributes": True}


class StaffResponse(BaseModel):
    id: int
    full_name: str
    email: str
    department_id: int | None
    is_active: bool
    model_config = {"from_attributes": True}
