"""ConversationInsight repository - database queries for CRM insights."""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, Optional

async def create_insight(
    session: AsyncSession,
    session_id: str,
    interested_course: Optional[str] = None,
    budget: Optional[str] = None,
    hostel_requirement: Optional[bool] = None,
    scholarship_interest: Optional[bool] = None,
    marks: Optional[str] = None,
    city: Optional[str] = None,
    preferred_language: Optional[str] = None,
    lead_score: int = 0,
    sentiment: Optional[str] = None,
    intent: Optional[str] = None,
    last_topic: Optional[str] = None
) -> Dict[str, Any]:
    query = """
        INSERT INTO conversation_insights (
            session_id, interested_course, budget, hostel_requirement,
            scholarship_interest, marks, city, preferred_language,
            lead_score, sentiment, intent, last_topic, created_at, updated_at
        ) VALUES (
            :session_id, :interested_course, :budget, :hostel_requirement,
            :scholarship_interest, :marks, :city, :preferred_language,
            :lead_score, :sentiment, :intent, :last_topic, NOW(), NOW()
        )
        ON CONFLICT (session_id) DO UPDATE SET
            interested_course = EXCLUDED.interested_course,
            budget = EXCLUDED.budget,
            hostel_requirement = EXCLUDED.hostel_requirement,
            scholarship_interest = EXCLUDED.scholarship_interest,
            marks = EXCLUDED.marks,
            city = EXCLUDED.city,
            preferred_language = EXCLUDED.preferred_language,
            lead_score = EXCLUDED.lead_score,
            sentiment = EXCLUDED.sentiment,
            intent = EXCLUDED.intent,
            last_topic = EXCLUDED.last_topic,
            updated_at = NOW()
        RETURNING *
    """
    params = {
        "session_id": session_id,
        "interested_course": interested_course,
        "budget": budget,
        "hostel_requirement": hostel_requirement,
        "scholarship_interest": scholarship_interest,
        "marks": marks,
        "city": city,
        "preferred_language": preferred_language,
        "lead_score": lead_score,
        "sentiment": sentiment,
        "intent": intent,
        "last_topic": last_topic
    }
    result = await session.execute(text(query), params)
    await session.commit()
    return dict(result.mappings().first())

async def get_insight(session: AsyncSession, session_id: str) -> Optional[Dict[str, Any]]:
    query = "SELECT * FROM conversation_insights WHERE session_id = :session_id"
    result = await session.execute(text(query), {"session_id": session_id})
    row = result.mappings().first()
    return dict(row) if row else None
