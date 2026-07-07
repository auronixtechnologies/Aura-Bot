from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional, Literal

class ChatRequest(BaseModel):
    session_id: Optional[str] = Field(None, description="The session ID. If not provided, a new session is created.")
    message: str = Field(..., min_length=1, description="The user's question.")
    debug: Optional[bool] = Field(False, description="Enable debug mode returning scores and chunk details (admin only).")

class SourceInfo(BaseModel):
    document: str = Field(..., description="Name of the source document.")
    page: Optional[int] = Field(None, description="Page number of the source document chunk.")

class ChatResponse(BaseModel):
    session_id: str = Field(..., description="The session ID of the conversation.")
    answer: str = Field(..., description="The generated response from the AI bot.")
    intent: str = Field(..., description="The classified intent of the user message.")
    confidence: str = Field(..., description="The confidence level of the retrieval.")
    sources: List[SourceInfo] = Field(..., description="Sources cited for the response.")
    message_id: Optional[int] = Field(None, description="The message ID of the generated bot response.")
    retrieved_chunks: Optional[List[dict]] = Field(None, description="Debug chunks information.")
    documents: Optional[List[str]] = Field(None, description="Debug document names.")
    scores: Optional[List[float]] = Field(None, description="Debug retrieval similarity scores.")

    class Config:
        from_attributes = True

class ChatMessageResponse(BaseModel):
    id: int
    session_id: str
    role: str
    message: str
    intent: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class FeedbackRequest(BaseModel):
    chat_id: int = Field(..., description="The message ID of the model response to submit feedback for.")
    rating: Literal["helpful", "not_helpful"] = Field(..., description="Rating (helpful or not_helpful).")
