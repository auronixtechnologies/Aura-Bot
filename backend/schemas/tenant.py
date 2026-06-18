from pydantic import BaseModel
from typing import Optional

class TenantBase(BaseModel):
    name: str
    subdomain: str
    is_active: Optional[bool] = True
    is_deleted: Optional[bool] = False

class TenantCreate(TenantBase):
    pass

class TenantResponse(TenantBase):
    id: int

    class Config:
        from_attributes = True
