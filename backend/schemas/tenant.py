from pydantic import BaseModel, Field
from typing import Optional

class TenantBase(BaseModel):
    name: str = Field(..., min_length=1)
    subdomain: str = Field(..., min_length=1, pattern="^[a-zA-Z0-9-]+$")
    is_active: Optional[bool] = True
    is_deleted: Optional[bool] = False

class TenantCreate(TenantBase):
    pass

class TenantResponse(TenantBase):
    id: int

    class Config:
        from_attributes = True
