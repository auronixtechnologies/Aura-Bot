from typing import AsyncGenerator, Optional
from fastapi import Depends, HTTPException, status, Header
from fastapi.security import OAuth2PasswordBearer
from jose import jwt
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession
from Utils.config import settings
from core.database import get_db as _get_db
from database import user_repository, tenant_repository
from schemas.token import TokenPayload

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")

async def get_db() -> AsyncGenerator:
    """Pass-through for the database session dependency."""
    async for db in _get_db():
        yield db

async def get_current_tenant(
    db: AsyncSession = Depends(get_db),
    x_tenant: Optional[str] = Header(None)
) -> Optional[dict]:
    """Resolves the current tenant from the X-Tenant header."""
    if not x_tenant or x_tenant == 'admin':
        return None
    
    tenant = await tenant_repository.get_tenant_by_subdomain(db, x_tenant)
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    if not tenant['is_active']:
        raise HTTPException(status_code=400, detail="Tenant is inactive")
    return tenant

async def get_current_user(
    db: AsyncSession = Depends(get_db), 
    token: str = Depends(oauth2_scheme),
    tenant: Optional[dict] = Depends(get_current_tenant)
) -> dict:
    """Validates the JWT token and ensures the user belongs to the active tenant."""
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
    except (jwt.JWTError, ValidationError):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate credentials",
        )
    user = await user_repository.get_user_by_id(db, int(token_data.sub))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # If not a superuser, they MUST belong to the current tenant
    if not user['is_superuser']:
        if not tenant or user['tenant_id'] != tenant['id']:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User does not belong to this college"
            )
            
    return user

async def get_current_active_user(current_user: dict = Depends(get_current_user)) -> dict:
    """Ensures the authenticated user is active."""
    if not current_user['is_active']:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

async def get_current_superuser(current_user: dict = Depends(get_current_user)) -> dict:
    """Ensures the authenticated user has superuser privileges."""
    if not current_user['is_superuser']:
        raise HTTPException(
            status_code=400, detail="The user doesn't have enough privileges"
        )
    return current_user
