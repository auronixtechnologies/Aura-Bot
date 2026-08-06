from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from core.database import Base

class VisitorProfile(Base):
    __tablename__ = "visitor_profiles"

    id = Column(Integer, primary_key=True, index=True)
    visitor_id = Column(String(255), ForeignKey("visitors.id", ondelete="CASCADE"), nullable=False, unique=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)

    # Academic
    interested_course = Column(String(100), nullable=True)
    alternative_courses = Column(JSON, default=list)
    preferred_department = Column(String(100), nullable=True)
    marks = Column(String(100), nullable=True)
    preferred_degree = Column(String(100), nullable=True)

    # Financial
    budget = Column(String(100), nullable=True)
    scholarship_interest = Column(Boolean, default=False)
    financial_aid_interest = Column(Boolean, default=False)

    # Accommodation
    hostel_required = Column(Boolean, default=False)
    transportation_required = Column(Boolean, default=False)

    # Personal
    preferred_language = Column(String(50), nullable=True)
    home_city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True)

    # Behaviour & Engagement
    frequently_asked_topics = Column(JSON, default=list)
    conversation_style = Column(String(50), default="STANDARD")
    returning_visitor_count = Column(Integer, default=1)
    total_conversations = Column(Integer, default=1)
    engagement_score = Column(Integer, default=0)

    # Journey & Communication
    admission_stage = Column(String(50), default="JUST_EXPLORING")
    wants_counselor = Column(Boolean, default=False)
    followup_requested = Column(Boolean, default=False)
    preferred_contact_time = Column(String(50), nullable=True)

    # Structured Memory & Audit
    memory_facts = Column(JSON, default=dict)       # e.g. {"interested_course": "AI & ML", "budget": "2 Lakhs"}
    memory_confidence = Column(JSON, default=dict)  # e.g. {"interested_course": 96, "budget": 82}
    fact_history = Column(JSON, default=list)       # History audit log of changes

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    visitor = relationship("Visitor")
    tenant = relationship("Tenant")
