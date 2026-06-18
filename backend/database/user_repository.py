"""User repository - database queries for user management."""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, Optional

async def get_user_by_email(session: AsyncSession, email: str) -> Optional[Dict[str, Any]]:
    """Fetch user details by email."""
    query = "SELECT * FROM users WHERE email = :email"
    result = await session.execute(text(query), {"email": email})
    row = result.mappings().first()
    return dict(row) if row else None

async def get_user_by_id(session: AsyncSession, user_id: int) -> Optional[Dict[str, Any]]:
    """Fetch user details by ID."""
    query = "SELECT * FROM users WHERE id = :id"
    result = await session.execute(text(query), {"id": user_id})
    row = result.mappings().first()
    return dict(row) if row else None

async def create_user(
    session: AsyncSession, 
    email: str, 
    hashed_password: str, 
    full_name: str, 
    is_superuser: bool, 
    tenant_id: int
) -> Dict[str, Any]:
    """Create a new user record."""
    query = """
        INSERT INTO users (email, hashed_password, full_name, is_active, is_superuser, tenant_id)
        VALUES (:email, :hashed_password, :full_name, true, :is_superuser, :tenant_id)
        RETURNING *
    """
    params = {
        "email": email,
        "hashed_password": hashed_password,
        "full_name": full_name,
        "is_superuser": is_superuser,
        "tenant_id": tenant_id
    }
    result = await session.execute(text(query), params)
    await session.commit()
    return dict(result.mappings().first())
