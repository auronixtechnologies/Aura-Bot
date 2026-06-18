from typing import List, Optional
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from Utils import dependencies as deps
from services.tenant_service import TenantService
from schemas.tenant import TenantCreate, TenantResponse

router = APIRouter()

@router.post("/", response_model=TenantResponse)
async def create_tenant(
    tenant_in: TenantCreate,
    db: AsyncSession = Depends(deps.get_db),
    current_user: dict = Depends(deps.get_current_superuser)
):
    return await TenantService.create_new_tenant(db, tenant_in.name, tenant_in.subdomain)

@router.get("/", response_model=List[TenantResponse])
async def get_tenants(
    skip: int = 0,
    limit: int = 100,
    is_active: bool = None,
    db: AsyncSession = Depends(deps.get_db),
    current_user: dict = Depends(deps.get_current_superuser)
):
    return await TenantService.list_tenants(db, is_active, skip, limit)

@router.delete("/{tenant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tenant(
    tenant_id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: dict = Depends(deps.get_current_superuser)
):
    await TenantService.remove_tenant(db, tenant_id)
    return None

@router.put("/{tenant_id}/activate", response_model=TenantResponse)
async def activate_tenant(
    tenant_id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: dict = Depends(deps.get_current_superuser)
):
    return await TenantService.toggle_tenant_status(db, tenant_id, True)

@router.put("/{tenant_id}/deactivate", response_model=TenantResponse)
async def deactivate_tenant(
    tenant_id: int,
    db: AsyncSession = Depends(deps.get_db),
    current_user: dict = Depends(deps.get_current_superuser)
):
    return await TenantService.toggle_tenant_status(db, tenant_id, False)

@router.get("/by-subdomain/{subdomain}", response_model=TenantResponse)
async def get_tenant_by_subdomain(
    subdomain: str,
    db: AsyncSession = Depends(deps.get_db)
):
    return await TenantService.resolve_subdomain(db, subdomain)
