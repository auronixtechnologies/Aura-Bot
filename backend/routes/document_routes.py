from typing import List
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from Utils import dependencies as deps
from services.document_service import DocumentService
from schemas.document import DocumentResponse

router = APIRouter()

@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    current_user: dict = Depends(deps.get_current_active_user)
):
    """
    Upload a college document (PDF, DOCX, TXT) and trigger RAG ingestion pipeline.
    Must be logged in as an active user of the tenant.
    """
    if not tenant:
        raise HTTPException(status_code=400, detail="X-Tenant header is required to upload documents.")
    return await DocumentService.upload_document(db, tenant["id"], file)

@router.get("/", response_model=List[DocumentResponse])
async def list_documents(
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    current_user: dict = Depends(deps.get_current_active_user)
):
    """
    List all uploaded documents for the current tenant.
    """
    if not tenant:
        raise HTTPException(status_code=400, detail="X-Tenant header is required.")
    return await DocumentService.list_documents(db, tenant["id"])

@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: int,
    db: AsyncSession = Depends(deps.get_db),
    tenant: dict = Depends(deps.get_current_tenant),
    current_user: dict = Depends(deps.get_current_active_user)
):
    """
    Delete a document and its parsed chunks.
    """
    if not tenant:
        raise HTTPException(status_code=400, detail="X-Tenant header is required.")
    deleted = await DocumentService.delete_document(db, document_id, tenant["id"])
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found.")
    return None
