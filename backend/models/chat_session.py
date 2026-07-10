import enum
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from core.database import Base

class ChatSessionStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"
    ARCHIVED = "ARCHIVED"

class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(String, primary_key=True, index=True) # UUID or string ID
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    visitor_id = Column(String, ForeignKey("visitors.id", ondelete="CASCADE"), nullable=True) # Nullable for migration Step 1
    title = Column(String(150), nullable=True)
    summary = Column(Text, nullable=True)
    status = Column(Enum(ChatSessionStatus), nullable=False, default=ChatSessionStatus.ACTIVE)
    lead_state = Column(JSON, nullable=True)
    message_count = Column(Integer, nullable=False, default=0)
    estimated_token_count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_activity_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    tenant = relationship("Tenant")
    user = relationship("User")
    visitor = relationship("Visitor")
