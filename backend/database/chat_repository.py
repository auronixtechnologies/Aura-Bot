"""Chat repository - database queries for chat sessions and history."""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any, Optional

async def create_chat_session(
    session: AsyncSession,
    session_id: str,
    tenant_id: int,
    user_id: Optional[int] = None
) -> Dict[str, Any]:
    query = """
        INSERT INTO chat_sessions (id, tenant_id, user_id, created_at)
        VALUES (:id, :tenant_id, :user_id, NOW())
        RETURNING *
    """
    params = {
        "id": session_id,
        "tenant_id": tenant_id,
        "user_id": user_id
    }
    result = await session.execute(text(query), params)
    await session.commit()
    return dict(result.mappings().first())

async def get_chat_session(session: AsyncSession, session_id: str, tenant_id: int) -> Optional[Dict[str, Any]]:
    query = "SELECT * FROM chat_sessions WHERE id = :id AND tenant_id = :tenant_id"
    result = await session.execute(text(query), {"id": session_id, "tenant_id": tenant_id})
    row = result.mappings().first()
    return dict(row) if row else None

async def update_chat_session_lead_state(session: AsyncSession, session_id: str, lead_state: Optional[dict]) -> None:
    import json
    query = "UPDATE chat_sessions SET lead_state = :lead_state WHERE id = :id"
    # Convert dict to JSON string or pass directly
    # PostgreSQL handles json/jsonb cast, but string works robustly
    await session.execute(text(query), {"lead_state": json.dumps(lead_state) if lead_state is not None else None, "id": session_id})
    await session.commit()


async def create_chat_message(
    session: AsyncSession,
    session_id: str,
    role: str,
    message: str,
    intent: Optional[str] = None
) -> Dict[str, Any]:
    query = """
        INSERT INTO chat_messages (session_id, role, message, intent, created_at)
        VALUES (:session_id, :role, :message, :intent, NOW())
        RETURNING *
    """
    params = {
        "session_id": session_id,
        "role": role,
        "message": message,
        "intent": intent
    }
    result = await session.execute(text(query), params)
    await session.commit()
    return dict(result.mappings().first())

async def get_recent_messages(session: AsyncSession, session_id: str, limit: int = 6) -> List[Dict[str, Any]]:
    query = """
        SELECT role, message
        FROM (
            SELECT role, message, created_at
            FROM chat_messages
            WHERE session_id = :session_id
            ORDER BY created_at DESC
            LIMIT :limit
        ) sub
        ORDER BY created_at ASC
    """
    result = await session.execute(text(query), {"session_id": session_id, "limit": limit})
    return [dict(row) for row in result.mappings().all()]

async def get_all_messages_for_session(session: AsyncSession, session_id: str) -> List[Dict[str, Any]]:
    query = """
        SELECT id, session_id, role, message, intent, created_at
        FROM chat_messages
        WHERE session_id = :session_id
        ORDER BY created_at ASC
    """
    result = await session.execute(text(query), {"session_id": session_id})
    return [dict(row) for row in result.mappings().all()]
