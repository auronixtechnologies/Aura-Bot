from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from core.database import Base

class RetrievalLog(Base):
    __tablename__ = "retrieval_logs"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    query = Column(Text, nullable=False)
    intent = Column(String(50), nullable=False)
    retrieval_method = Column(String(50), nullable=False)
    vector_score = Column(Float, nullable=True)
    keyword_score = Column(Float, nullable=True)
    final_score = Column(Float, nullable=True)
    confidence = Column(String(20), nullable=False)
    selected_chunk_ids = Column(JSON, nullable=True)  # List of IDs (ints)
    source_documents = Column(JSON, nullable=True)      # List of strings/dicts
    retrieval_time = Column(Float, nullable=True)       # Seconds (float)
    embedding_time = Column(Float, nullable=True)       # Seconds (float)
    llm_time = Column(Float, nullable=True)             # Seconds (float)
    total_time = Column(Float, nullable=True)           # Seconds (float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    tenant = relationship("Tenant")
