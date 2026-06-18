from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from core.database import Base

class FailedQuery(Base):
    __tablename__ = "failed_queries"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    query = Column(Text, nullable=False)
    intent = Column(String(50), nullable=False)
    reason = Column(String(50), nullable=False)  # NO_DOCUMENT_FOUND, LOW_CONFIDENCE, GUARDRAIL_BLOCKED, NO_RELEVANT_CHUNKS
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    tenant = relationship("Tenant")
