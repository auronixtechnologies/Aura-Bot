from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from core.database import Base

class ConversationInsight(Base):
    __tablename__ = "conversation_insights"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, ForeignKey("chat_sessions.id", ondelete="CASCADE"), unique=True, nullable=False)
    interested_course = Column(String(100), nullable=True)
    budget = Column(String(100), nullable=True)
    hostel_requirement = Column(Boolean, nullable=True)
    scholarship_interest = Column(Boolean, nullable=True)
    marks = Column(String(100), nullable=True)
    city = Column(String(100), nullable=True)
    preferred_language = Column(String(50), nullable=True)
    lead_score = Column(Integer, nullable=True, default=0)
    sentiment = Column(String(50), nullable=True)
    intent = Column(String(100), nullable=True)
    last_topic = Column(String(150), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    session = relationship("ChatSession")
