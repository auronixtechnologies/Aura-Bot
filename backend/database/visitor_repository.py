"""Visitor repository - database queries for Visitor lifecycle management."""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, Optional

async def create_visitor(
    session: AsyncSession,
    visitor_id: str,
    tenant_id: int,
    status: str = "ANONYMOUS",
    preferred_language: Optional[str] = None,
    device_hash: Optional[str] = None
) -> Dict[str, Any]:
    query = """
        INSERT INTO visitors (id, tenant_id, status, preferred_language, device_hash, created_at, last_seen_at)
        VALUES (:id, :tenant_id, :status, :preferred_language, :device_hash, NOW(), NOW())
        RETURNING *
    """
    params = {
        "id": visitor_id,
        "tenant_id": tenant_id,
        "status": status,
        "preferred_language": preferred_language,
        "device_hash": device_hash
    }
    result = await session.execute(text(query), params)
    await session.commit()
    return dict(result.mappings().first())

async def get_visitor(session: AsyncSession, visitor_id: str, tenant_id: int) -> Optional[Dict[str, Any]]:
    query = "SELECT * FROM visitors WHERE id = :id AND tenant_id = :tenant_id"
    result = await session.execute(text(query), {"id": visitor_id, "tenant_id": tenant_id})
    row = result.mappings().first()
    return dict(row) if row else None

async def update_visitor_status(session: AsyncSession, visitor_id: str, status: str) -> None:
    query = "UPDATE visitors SET status = :status, last_seen_at = NOW() WHERE id = :id"
    await session.execute(text(query), {"status": status, "id": visitor_id})
    await session.commit()

async def link_visitor_to_lead(session: AsyncSession, visitor_id: str, lead_id: int, status: str = "LEAD") -> None:
    query = "UPDATE visitors SET lead_id = :lead_id, status = :status, last_seen_at = NOW() WHERE id = :id"
    await session.execute(text(query), {"lead_id": lead_id, "status": status, "id": visitor_id})
    await session.commit()

async def update_visitor_last_seen(session: AsyncSession, visitor_id: str) -> None:
    query = "UPDATE visitors SET last_seen_at = NOW() WHERE id = :id"
    await session.execute(text(query), {"id": visitor_id})
    await session.commit()
