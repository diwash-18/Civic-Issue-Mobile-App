from pydantic import BaseModel, Field


class StaffStatusRequest(BaseModel):
    status: str = Field(pattern="^(IN_PROGRESS|ON_HOLD|RESOLVED)$")
    remark: str | None = Field(default=None, max_length=2000)
