from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from core.database import Base

class StudentLead(Base):
    __tablename__ = "student_leads"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=True)
    email = Column(String(100), nullable=True)
    mobile = Column(String(20), nullable=True)
    interested_course = Column(String(100), nullable=True)
    city = Column(String(100), nullable=True)
    source = Column(String(100), nullable=True, default="chatbot")
    lead_status = Column(String(50), nullable=False, default="NEW")  # NEW, CONTACTED, INTERESTED, APPLICATION_STARTED, APPLICATION_SUBMITTED, ENROLLED, LOST
    lead_score = Column(String(20), nullable=False, default="LOW")     # HIGH, MEDIUM, LOW
    last_contacted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    tenant = relationship("Tenant")
