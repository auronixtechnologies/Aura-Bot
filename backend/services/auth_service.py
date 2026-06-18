from datetime import timedelta
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from database import user_repository, tenant_repository
from Utils.security import verify_password, create_access_token, get_password_hash
from Utils.config import settings

class AuthService:
    @staticmethod
    async def authenticate_user(db: AsyncSession, username: str, password: str, tenant: Optional[dict]):
        user = await user_repository.get_user_by_email(db, username)
        if not user or not verify_password(password, user['hashed_password']):
            raise HTTPException(status_code=400, detail="Incorrect username or password")
        
        # Isolation Logic
        if user['is_superuser']:
            if tenant is not None:
                 raise HTTPException(status_code=400, detail="Superadmin must login from the admin portal")
        else:
            if tenant is None:
                user_tenant = await tenant_repository.get_tenant_by_id(db, user['tenant_id'])
                subdomain = user_tenant['subdomain'] if user_tenant else "your-college"
                raise HTTPException(
                    status_code=400, 
                    detail=f"Please login from your college portal at {subdomain}.localhost"
                )
            elif user['tenant_id'] != tenant['id']:
                raise HTTPException(status_code=400, detail="You do not belong to this college portal")

        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        return {
            "access_token": create_access_token(user['id'], expires_delta=access_token_expires),
            "token_type": "bearer",
        }

    @staticmethod
    async def register_new_user(db: AsyncSession, email: str, password: str, full_name: str, is_superuser: bool, tenant_id: int):
        existing = await user_repository.get_user_by_email(db, email)
        if existing:
            raise HTTPException(status_code=400, detail="Username already exists")
        
        hashed_password = get_password_hash(password)
        return await user_repository.create_user(db, email, hashed_password, full_name, is_superuser, tenant_id)
