import enum
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from core.database import Base

class VisitorStatus(str, enum.Enum):
    ANONYMOUS = "ANONYMOUS"
    IDENTIFIED = "IDENTIFIED"
    LEAD = "LEAD"
    APPLICATION_STARTED = "APPLICATION_STARTED"
    APPLICATION_SUBMITTED = "APPLICATION_SUBMITTED"

class Visitor(Base):
    __tablename__ = "visitors"

    id = Column(String, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    lead_id = Column(Integer, ForeignKey("student_leads.id", ondelete="SET NULL"), nullable=True)
    status = Column(Enum(VisitorStatus), nullable=False, default=VisitorStatus.ANONYMOUS)
    preferred_language = Column(String(10), nullable=True)
    device_hash = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_seen_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    tenant = relationship("Tenant")
    lead = relationship("StudentLead")
