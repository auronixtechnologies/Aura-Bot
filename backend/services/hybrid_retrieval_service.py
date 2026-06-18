import time
from sqlalchemy.ext.asyncio import AsyncSession
from database import knowledge_repository
from services.embedding_service import EmbeddingService
from typing import List, Dict, Any, Tuple, Union

class HybridRetrievalService:
    @staticmethod
    async def retrieve_chunks(
        db: AsyncSession,
        tenant_id: int,
        query: str,
        limit: int = 5,
        return_timings: bool = False
    ) -> Union[List[Dict[str, Any]], Tuple[List[Dict[str, Any]], Dict[str, Any]]]:
        """
        Executes hybrid retrieval: Vector Search + PostgreSQL Full Text Search (FTS).
        Merges results using Reciprocal Rank Fusion (RRF) and deduplicates.
        """
        # 1. Generate query embedding
        start_emb = time.perf_counter()
        query_embedding = await EmbeddingService.generate_embedding(query)
        embedding_time = time.perf_counter() - start_emb

        start_db = time.perf_counter()
        # 2. Get top 10 chunks from Vector Search
        vector_chunks = await knowledge_repository.get_top_chunks(
            db, tenant_id, query_embedding, limit=10
        )

        # 3. Get top 10 chunks from Full Text Search (FTS)
        fts_chunks = await knowledge_repository.get_top_chunks_fts(
            db, tenant_id, query, query_embedding, limit=10
        )

        # 4. Merge results & Remove duplicates
        unique_chunks = {}
        for chunk in vector_chunks:
            key = (chunk["document_name"], chunk["page_number"], chunk["chunk_index"])
            unique_chunks[key] = chunk

        for chunk in fts_chunks:
            key = (chunk["document_name"], chunk["page_number"], chunk["chunk_index"])
            if key not in unique_chunks:
                unique_chunks[key] = chunk

        # 5. Rerank using Reciprocal Rank Fusion (RRF)
        rrf_scores = {}
        
        for rank, chunk in enumerate(vector_chunks):
            key = (chunk["document_name"], chunk["page_number"], chunk["chunk_index"])
            rrf_scores[key] = rrf_scores.get(key, 0.0) + 1.0 / (60.0 + (rank + 1))

        for rank, chunk in enumerate(fts_chunks):
            key = (chunk["document_name"], chunk["page_number"], chunk["chunk_index"])
            rrf_scores[key] = rrf_scores.get(key, 0.0) + 1.0 / (60.0 + (rank + 1))

        # Sort keys by RRF score in descending order
        sorted_keys = sorted(rrf_scores.keys(), key=lambda k: rrf_scores[k], reverse=True)

        # Slice to the desired limit
        merged_chunks = []
        for key in sorted_keys[:limit]:
            merged_chunks.append(unique_chunks[key])
            
        retrieval_time = time.perf_counter() - start_db

        if return_timings:
            max_vector_score = max((c["similarity"] for c in vector_chunks), default=0.0)
            max_fts_score = max((c.get("fts_rank", 0.0) for c in fts_chunks), default=0.0)
            timings = {
                "embedding_time": embedding_time,
                "retrieval_time": retrieval_time,
                "max_vector_score": max_vector_score,
                "max_fts_score": max_fts_score
            }
            return merged_chunks, timings

        return merged_chunks

