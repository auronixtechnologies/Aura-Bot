"""Knowledge repository - database queries for document and chunk management."""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any, Optional

async def create_document(
    session: AsyncSession,
    tenant_id: int,
    file_name: str,
    file_type: str,
    upload_status: str = "pending"
) -> Dict[str, Any]:
    query = """
        INSERT INTO knowledge_documents (tenant_id, file_name, file_type, upload_status, created_at)
        VALUES (:tenant_id, :file_name, :file_type, :upload_status, NOW())
        RETURNING *
    """
    params = {
        "tenant_id": tenant_id,
        "file_name": file_name,
        "file_type": file_type,
        "upload_status": upload_status
    }
    result = await session.execute(text(query), params)
    await session.commit()
    return dict(result.mappings().first())

async def get_document_by_id(session: AsyncSession, doc_id: int, tenant_id: int) -> Optional[Dict[str, Any]]:
    query = "SELECT * FROM knowledge_documents WHERE id = :id AND tenant_id = :tenant_id"
    result = await session.execute(text(query), {"id": doc_id, "tenant_id": tenant_id})
    row = result.mappings().first()
    return dict(row) if row else None

async def get_documents_by_tenant(session: AsyncSession, tenant_id: int) -> List[Dict[str, Any]]:
    query = "SELECT * FROM knowledge_documents WHERE tenant_id = :tenant_id ORDER BY created_at DESC"
    result = await session.execute(text(query), {"tenant_id": tenant_id})
    return [dict(row) for row in result.mappings().all()]

async def update_document_status(session: AsyncSession, doc_id: int, status: str) -> Optional[Dict[str, Any]]:
    query = "UPDATE knowledge_documents SET upload_status = :status WHERE id = :id RETURNING *"
    result = await session.execute(text(query), {"status": status, "id": doc_id})
    await session.commit()
    row = result.mappings().first()
    return dict(row) if row else None

async def delete_document(session: AsyncSession, doc_id: int, tenant_id: int) -> bool:
    query = "DELETE FROM knowledge_documents WHERE id = :id AND tenant_id = :tenant_id RETURNING id"
    result = await session.execute(text(query), {"id": doc_id, "tenant_id": tenant_id})
    await session.commit()
    return result.rowcount > 0

async def create_chunks(session: AsyncSession, chunks: List[Dict[str, Any]]):
    if not chunks:
        return
    query = """
        INSERT INTO knowledge_chunks (tenant_id, document_id, chunk_text, embedding, page_number, chunk_index, created_at)
        VALUES (:tenant_id, :document_id, :chunk_text, CAST(:embedding AS vector), :page_number, :chunk_index, NOW())
    """
    # Wait, we can prepare the parameters and execute
    for chunk in chunks:
        # Format embedding array to string for pgvector format
        embedding_str = f"[{','.join(map(str, chunk['embedding']))}]"
        params = {
            "tenant_id": chunk["tenant_id"],
            "document_id": chunk["document_id"],
            "chunk_text": chunk["chunk_text"],
            "embedding": embedding_str,
            "page_number": chunk["page_number"],
            "chunk_index": chunk["chunk_index"]
        }
        await session.execute(text(query), params)
    await session.commit()

async def get_top_chunks(
    session: AsyncSession,
    tenant_id: int,
    query_embedding: List[float],
    limit: int = 5
) -> List[Dict[str, Any]]:
    query = """
        SELECT c.id, c.chunk_text, c.page_number, c.chunk_index, d.file_name as document_name,
               1 - (c.embedding <=> CAST(:query_embedding AS vector)) as similarity
        FROM knowledge_chunks c
        JOIN knowledge_documents d ON c.document_id = d.id
        WHERE c.tenant_id = :tenant_id
        ORDER BY c.embedding <=> CAST(:query_embedding AS vector) ASC
        LIMIT :limit
    """
    embedding_str = f"[{','.join(map(str, query_embedding))}]"
    result = await session.execute(text(query), {
        "tenant_id": tenant_id,
        "query_embedding": embedding_str,
        "limit": limit
    })
    return [dict(row) for row in result.mappings().all()]


async def get_top_chunks_fts(
    session: AsyncSession,
    tenant_id: int,
    query: str,
    query_embedding: List[float],
    limit: int = 5
) -> List[Dict[str, Any]]:
    sql = """
        SELECT c.id, c.chunk_text, c.page_number, c.chunk_index, d.file_name as document_name,
               1 - (c.embedding <=> CAST(:query_embedding AS vector)) as similarity,
               ts_rank(to_tsvector('english', c.chunk_text), websearch_to_tsquery('english', :query)) as fts_rank
        FROM knowledge_chunks c
        JOIN knowledge_documents d ON c.document_id = d.id
        WHERE c.tenant_id = :tenant_id
          AND to_tsvector('english', c.chunk_text) @@ websearch_to_tsquery('english', :query)
        ORDER BY fts_rank DESC
        LIMIT :limit
    """
    embedding_str = f"[{','.join(map(str, query_embedding))}]"
    result = await session.execute(text(sql), {
        "tenant_id": tenant_id,
        "query": query,
        "query_embedding": embedding_str,
        "limit": limit
    })
    return [dict(row) for row in result.mappings().all()]


