"""Chat repository - database queries for chat sessions and history."""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any, Optional

async def create_chat_session(
    session: AsyncSession,
    session_id: str,
    tenant_id: int,
    user_id: Optional[int] = None,
    visitor_id: Optional[str] = None
) -> Dict[str, Any]:
    query = """
        INSERT INTO chat_sessions (id, tenant_id, user_id, visitor_id, created_at, last_activity_at)
        VALUES (:id, :tenant_id, :user_id, :visitor_id, NOW(), NOW())
        RETURNING *
    """
    params = {
        "id": session_id,
        "tenant_id": tenant_id,
        "user_id": user_id,
        "visitor_id": visitor_id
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
    
    # Inline update of chat session metrics
    tokens = len(message) // 4
    update_session = """
        UPDATE chat_sessions
        SET message_count = message_count + 1,
            estimated_token_count = estimated_token_count + :tokens,
            last_activity_at = NOW()
        WHERE id = :session_id
    """
    await session.execute(text(update_session), {"session_id": session_id, "tokens": tokens})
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


async def list_conversations_for_visitor(
    session: AsyncSession,
    visitor_id: str,
    tenant_id: int,
    limit: int = 10,
    offset: int = 0
) -> List[Dict[str, Any]]:
    query = """
        SELECT * FROM chat_sessions
        WHERE visitor_id = :visitor_id AND tenant_id = :tenant_id
        ORDER BY last_activity_at DESC
        LIMIT :limit OFFSET :offset
    """
    params = {
        "visitor_id": visitor_id,
        "tenant_id": tenant_id,
        "limit": limit,
        "offset": offset
    }
    result = await session.execute(text(query), params)
    return [dict(row) for row in result.mappings().all()]


async def increment_message_count_and_tokens(
    session: AsyncSession,
    session_id: str,
    additional_tokens: int = 0
) -> None:
    query = """
        UPDATE chat_sessions
        SET message_count = message_count + 1,
            estimated_token_count = estimated_token_count + :additional_tokens,
            last_activity_at = NOW()
        WHERE id = :session_id
    """
    await session.execute(text(query), {"session_id": session_id, "additional_tokens": additional_tokens})
    await session.commit()


async def update_session_summary_and_title(
    session: AsyncSession,
    session_id: str,
    summary: Optional[str] = None,
    title: Optional[str] = None
) -> None:
    # Build dynamic query to avoid overwriting existing non-null fields with null
    set_clauses = []
    params = {"session_id": session_id}
    if summary is not None:
        set_clauses.append("summary = :summary")
        params["summary"] = summary
    if title is not None:
        set_clauses.append("title = :title")
        params["title"] = title
    
    if not set_clauses:
        return
        
    query = f"UPDATE chat_sessions SET {', '.join(set_clauses)}, last_activity_at = NOW() WHERE id = :session_id"
    await session.execute(text(query), params)
    await session.commit()


async def update_session_status(
    session: AsyncSession,
    session_id: str,
    status: str
) -> None:
    query = "UPDATE chat_sessions SET status = :status, last_activity_at = NOW() WHERE id = :session_id"
    await session.execute(text(query), {"status": status, "session_id": session_id})
    await session.commit()


async def associate_visitor_to_session(
    session: AsyncSession,
    session_id: str,
    visitor_id: str
) -> None:
    query = "UPDATE chat_sessions SET visitor_id = :visitor_id WHERE id = :session_id"
    await session.execute(text(query), {"visitor_id": visitor_id, "session_id": session_id})
    await session.commit()

