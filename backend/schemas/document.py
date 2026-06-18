from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class DocumentResponse(BaseModel):
    id: int
    tenant_id: int
    file_name: str
    file_type: str
    upload_status: str
    created_at: datetime

    class Config:
        from_attributes = True
