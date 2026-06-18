"""Tenant repository - database queries for tenant management."""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any, Optional

async def get_all_tenants(session: AsyncSession, is_active: Optional[bool] = None, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
    """Get all non-deleted tenants with optional activity filter."""
    query = "SELECT * FROM tenants WHERE is_deleted = false"
    params = {"skip": skip, "limit": limit}
    
    if is_active is not None:
        query += " AND is_active = :is_active"
        params["is_active"] = is_active
    
    query += " OFFSET :skip LIMIT :limit"
    
    result = await session.execute(text(query), params)
    return [dict(row) for row in result.mappings().all()]

async def get_tenant_by_id(session: AsyncSession, tenant_id: int) -> Optional[Dict[str, Any]]:
    """Fetch a single tenant by its ID."""
    query = "SELECT * FROM tenants WHERE id = :id AND is_deleted = false"
    result = await session.execute(text(query), {"id": tenant_id})
    row = result.mappings().first()
    return dict(row) if row else None

async def get_tenant_by_subdomain(session: AsyncSession, subdomain: str) -> Optional[Dict[str, Any]]:
    """Fetch a tenant by its subdomain."""
    query = "SELECT * FROM tenants WHERE subdomain = :subdomain AND is_deleted = false"
    result = await session.execute(text(query), {"subdomain": subdomain})
    row = result.mappings().first()
    return dict(row) if row else None

async def create_tenant(session: AsyncSession, name: str, subdomain: str, is_active: bool = True) -> Dict[str, Any]:
    """Insert a new tenant into the database."""
    query = """
        INSERT INTO tenants (name, subdomain, is_active, is_deleted, created_at)
        VALUES (:name, :subdomain, :is_active, false, NOW())
        RETURNING *
    """
    params = {
        "name": name,
        "subdomain": subdomain,
        "is_active": is_active
    }
    result = await session.execute(text(query), params)
    await session.commit()
    return dict(result.mappings().first())

async def update_tenant_status(session: AsyncSession, tenant_id: int, is_active: bool) -> Optional[Dict[str, Any]]:
    """Update the active status of a tenant."""
    query = "UPDATE tenants SET is_active = :is_active WHERE id = :id RETURNING *"
    result = await session.execute(text(query), {"is_active": is_active, "id": tenant_id})
    await session.commit()
    row = result.mappings().first()
    return dict(row) if row else None

async def soft_delete_tenant(session: AsyncSession, tenant_id: int) -> Optional[Dict[str, Any]]:
    """Mark a tenant as deleted without removing the row."""
    query = "UPDATE tenants SET is_deleted = true WHERE id = :id RETURNING *"
    result = await session.execute(text(query), {"id": tenant_id})
    await session.commit()
    row = result.mappings().first()
    return dict(row) if row else None
