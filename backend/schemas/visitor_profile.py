from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class VisitorProfileSchema(BaseModel):
    visitor_id: str
    tenant_id: int
    interested_course: Optional[str] = None
    alternative_courses: List[str] = Field(default_factory=list)
    preferred_department: Optional[str] = None
    marks: Optional[str] = None
    preferred_degree: Optional[str] = None
    budget: Optional[str] = None
    scholarship_interest: bool = False
    financial_aid_interest: bool = False
    hostel_required: bool = False
    transportation_required: bool = False
    preferred_language: Optional[str] = None
    home_city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    frequently_asked_topics: List[str] = Field(default_factory=list)
    conversation_style: str = "STANDARD"
    returning_visitor_count: int = 1
    total_conversations: int = 1
    engagement_score: int = 0
    admission_stage: str = "JUST_EXPLORING"
    wants_counselor: bool = False
    followup_requested: bool = False
    preferred_contact_time: Optional[str] = None
    memory_facts: Dict[str, Any] = Field(default_factory=dict)
    memory_confidence: Dict[str, int] = Field(default_factory=dict)
    fact_history: List[Dict[str, Any]] = Field(default_factory=list)

    class Config:
        from_attributes = True
