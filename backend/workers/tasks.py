import asyncio
import os
from workers.celery_app import celery_app
from core.database import AsyncSessionLocal
from database import knowledge_repository
from services.embedding_service import EmbeddingService
import pypdf
import docx

UPLOAD_DIR = "./uploads"

@celery_app.task(name="workers.tasks.process_document_task")
def process_document_task(document_id: int):
    """Celery task wrapper to process document in a synchronous event loop."""
    return asyncio.run(process_document(document_id))

async def process_document(document_id: int):
    print(f"[Ingestion] Starting ingestion for document_id={document_id}...")
    try:
        async with AsyncSessionLocal() as session:
            from sqlalchemy import text
            query = "SELECT * FROM knowledge_documents WHERE id = :id"
            result = await session.execute(text(query), {"id": document_id})
            doc = result.mappings().first()
            if not doc:
                print(f"[Ingestion] Document ID {document_id} not found in database.")
                return

            tenant_id = doc["tenant_id"]
            file_name = doc["file_name"]
            file_type = doc["file_type"]

            # 2. Update status to processing
            await knowledge_repository.update_document_status(session, document_id, "processing")

            # Resolve path
            file_path = os.path.join(UPLOAD_DIR, f"{tenant_id}_{document_id}.{file_type}")
            if not os.path.exists(file_path):
                print(f"[Ingestion] File not found at {file_path}")
                await knowledge_repository.update_document_status(session, document_id, "failed")
                return

            try:
                pages_data = [] # List of tuple (page_num, text)

                # 3. Extract text
                if file_type == "pdf":
                    reader = pypdf.PdfReader(file_path)
                    for idx, page in enumerate(reader.pages):
                        page_text = page.extract_text() or ""
                        pages_data.append((idx + 1, page_text))
                elif file_type == "docx":
                    doc_obj = docx.Document(file_path)
                    full_text = "\n".join([p.text for p in doc_obj.paragraphs])
                    pages_data.append((1, full_text))
                else: # txt
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        full_text = f.read()
                    pages_data.append((1, full_text))

                # 4. Chunk text (150 words/tokens, 30 overlap)
                chunks_to_insert = []
                chunk_idx = 0

                for page_num, text_content in pages_data:
                    words = text_content.split()
                    if not words:
                        continue
                    i = 0
                    while i < len(words):
                        chunk_words = words[i:i + 150]
                        chunk_text = " ".join(chunk_words)
                        
                        # Generate embedding
                        print(f"[Ingestion] Generating embedding for chunk {chunk_idx} of doc {document_id}...")
                        embedding = await EmbeddingService.generate_embedding(chunk_text)
                        
                        chunks_to_insert.append({
                            "tenant_id": tenant_id,
                            "document_id": document_id,
                            "chunk_text": chunk_text,
                            "embedding": embedding,
                            "page_number": page_num,
                            "chunk_index": chunk_idx
                        })
                        
                        chunk_idx += 1
                        if len(words) <= 150:
                            break
                        i += (150 - 30) # 30 words/tokens overlap

                # 5. Insert chunks
                if chunks_to_insert:
                    await knowledge_repository.create_chunks(session, chunks_to_insert)
                    print(f"[Ingestion] Inserted {len(chunks_to_insert)} chunks for document {document_id}.")
                
                # 6. Update status to completed
                await knowledge_repository.update_document_status(session, document_id, "completed")
                print(f"[Ingestion] Ingestion completed successfully for document {document_id}.")

            except Exception as e:
                print(f"[Ingestion] Ingestion failed for document {document_id}. Error: {str(e)}")
                await knowledge_repository.update_document_status(session, document_id, "failed")
    finally:
        from core.database import engine
        print("[Ingestion] Disposing database connection pool...")
        await engine.dispose()

