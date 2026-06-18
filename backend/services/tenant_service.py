from sqlalchemy.ext.asyncio import AsyncSession
from database import tenant_repository
from fastapi import HTTPException

class TenantService:
    @staticmethod
    async def list_tenants(db: AsyncSession, is_active: bool = None, skip: int = 0, limit: int = 100):
        return await tenant_repository.get_all_tenants(db, is_active, skip, limit)

    @staticmethod
    async def create_new_tenant(db: AsyncSession, name: str, subdomain: str):
        existing = await tenant_repository.get_tenant_by_subdomain(db, subdomain)
        if existing:
            raise HTTPException(status_code=400, detail="Subdomain already exists")
        return await tenant_repository.create_tenant(db, name, subdomain)

    @staticmethod
    async def toggle_tenant_status(db: AsyncSession, tenant_id: int, activate: bool):
        tenant = await tenant_repository.get_tenant_by_id(db, tenant_id)
        if not tenant:
            raise HTTPException(status_code=404, detail="Tenant not found")
        return await tenant_repository.update_tenant_status(db, tenant_id, activate)

    @staticmethod
    async def remove_tenant(db: AsyncSession, tenant_id: int):
        tenant = await tenant_repository.get_tenant_by_id(db, tenant_id)
        if not tenant:
            raise HTTPException(status_code=404, detail="Tenant not found")
        return await tenant_repository.soft_delete_tenant(db, tenant_id)

    @staticmethod
    async def resolve_subdomain(db: AsyncSession, subdomain: str):
        tenant = await tenant_repository.get_tenant_by_subdomain(db, subdomain)
        if not tenant:
            raise HTTPException(status_code=404, detail="College not found")
        if not tenant['is_active']:
            raise HTTPException(status_code=400, detail="College account is inactive")
        return tenant
