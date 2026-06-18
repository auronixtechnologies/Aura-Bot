import os
import shutil
from fastapi import UploadFile, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from database import knowledge_repository
from workers.tasks import process_document_task
from typing import List, Dict, Any

UPLOAD_DIR = "./uploads"

class DocumentService:
    @staticmethod
    async def upload_document(
        db: AsyncSession,
        tenant_id: int,
        file: UploadFile
    ) -> Dict[str, Any]:
        # Validate file type
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in [".pdf", ".docx", ".txt"]:
            raise HTTPException(status_code=400, detail="Unsupported file format. Only PDF, DOCX, and TXT are supported.")

        # Ensure upload directory exists
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        
        # Save to database first to get document ID
        doc_record = await knowledge_repository.create_document(
            db,
            tenant_id=tenant_id,
            file_name=file.filename,
            file_type=file_ext.replace(".", ""),
            upload_status="pending"
        )
        
        doc_id = doc_record["id"]
        
        # Save file to disk using unique name to avoid overwrites
        file_path = os.path.join(UPLOAD_DIR, f"{tenant_id}_{doc_id}{file_ext}")
        try:
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
        except Exception as e:
            # If disk write fails, delete database entry
            await knowledge_repository.delete_document(db, doc_id, tenant_id)
            raise HTTPException(status_code=500, detail=f"Failed to write file to disk: {str(e)}")

        # Trigger celery task asynchronously
        try:
            process_document_task.delay(doc_id)
        except Exception as e:
            print(f"Error triggering celery task: {str(e)}")

        return doc_record

    @staticmethod
    async def list_documents(db: AsyncSession, tenant_id: int) -> List[Dict[str, Any]]:
        return await knowledge_repository.get_documents_by_tenant(db, tenant_id)

    @staticmethod
    async def delete_document(db: AsyncSession, doc_id: int, tenant_id: int) -> bool:
        doc = await knowledge_repository.get_document_by_id(db, doc_id, tenant_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Delete from disk
        file_ext = "." + doc["file_type"]
        file_path = os.path.join(UPLOAD_DIR, f"{tenant_id}_{doc_id}{file_ext}")
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception as e:
                print(f"Error deleting file from disk: {str(e)}")
                
        # Delete from database (which cascade deletes chunks)
        return await knowledge_repository.delete_document(db, doc_id, tenant_id)
