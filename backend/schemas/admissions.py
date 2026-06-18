from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from typing import Optional, Dict, Any, List

class LeadCreate(BaseModel):
    name: str = Field(..., max_length=100)
    email: str = Field(..., max_length=100)
    mobile: str = Field(..., max_length=20)
    interested_course: str = Field(..., max_length=100)
    city: Optional[str] = Field(None, max_length=100)
    source: Optional[str] = Field("api", max_length=100)

class LeadResponse(BaseModel):
    id: int
    tenant_id: int
    name: Optional[str]
    email: Optional[str]
    mobile: Optional[str]
    interested_course: Optional[str]
    city: Optional[str]
    source: Optional[str]
    lead_status: str
    lead_score: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class TicketCreate(BaseModel):
    student_name: str = Field(..., max_length=100)
    email: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    issue_category: str = Field(..., max_length=100)  # Admissions, Hostel, Scholarship, Transport, Technical Support
    issue_summary: str

class TicketResponse(BaseModel):
    id: int
    tenant_id: int
    student_name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    issue_category: Optional[str]
    issue_summary: Optional[str]
    status: str
    assigned_to: Optional[int]
    chat_transcript: Optional[Dict[str, Any]]
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class LeadUpdate(BaseModel):
    lead_status: Optional[str] = None
    lead_score: Optional[str] = None

class TicketUpdate(BaseModel):
    status: Optional[str] = None
    assigned_to: Optional[int] = None

