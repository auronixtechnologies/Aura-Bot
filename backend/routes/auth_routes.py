from typing import Optional
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from Utils import dependencies as deps
from services.auth_service import AuthService
from schemas.token import Token
from schemas.user import UserCreate, UserResponse

router = APIRouter()

@router.post("/login", response_model=Token)
async def login_access_token(
    db: AsyncSession = Depends(deps.get_db), 
    form_data: OAuth2PasswordRequestForm = Depends(),
    tenant: Optional[dict] = Depends(deps.get_current_tenant)
):
    return await AuthService.authenticate_user(db, form_data.username, form_data.password, tenant)

@router.post("/register", response_model=UserResponse)
async def register_user(user_in: UserCreate, db: AsyncSession = Depends(deps.get_db)):
    return await AuthService.register_new_user(
        db, user_in.email, user_in.password, user_in.full_name, user_in.is_superuser, user_in.tenant_id
    )
