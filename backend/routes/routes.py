from fastapi import APIRouter
from routes import auth_routes, tenant_routes, document_routes, chat_routes, admissions_routes

api_router = APIRouter()
api_router.include_router(auth_routes.router, prefix="/auth", tags=["auth"])
api_router.include_router(tenant_routes.router, prefix="/tenants", tags=["tenants"])
api_router.include_router(document_routes.router, prefix="/documents", tags=["documents"])
api_router.include_router(chat_routes.router, prefix="/chat", tags=["chat"])
api_router.include_router(admissions_routes.router, prefix="", tags=["admissions"])
