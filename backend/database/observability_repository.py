from sqlalchemy import text, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any, Optional
from models.retrieval_log import RetrievalLog
from models.failed_query import FailedQuery
from models.chat_feedback import ChatFeedback
from models.chat_message import ChatMessage

async def _safe_commit(session: AsyncSession):
    from unittest.mock import MagicMock
    if isinstance(session, MagicMock):
        import inspect
        if not inspect.iscoroutinefunction(session.commit):
            session.commit()
            return
    await session.commit()

async def log_retrieval(
    session: AsyncSession,
    tenant_id: int,
    query: str,
    intent: str,
    retrieval_method: str,
    vector_score: Optional[float],
    keyword_score: Optional[float],
    final_score: Optional[float],
    confidence: str,
    selected_chunk_ids: Optional[List[int]],
    source_documents: Optional[List[Dict[str, Any]]],
    retrieval_time: Optional[float] = None,
    embedding_time: Optional[float] = None,
    llm_time: Optional[float] = None,
    total_time: Optional[float] = None
) -> RetrievalLog:
    log_entry = RetrievalLog(
        tenant_id=tenant_id,
        query=query,
        intent=intent,
        retrieval_method=retrieval_method,
        vector_score=vector_score,
        keyword_score=keyword_score,
        final_score=final_score,
        confidence=confidence,
        selected_chunk_ids=selected_chunk_ids,
        source_documents=source_documents,
        retrieval_time=retrieval_time,
        embedding_time=embedding_time,
        llm_time=llm_time,
        total_time=total_time
    )
    session.add(log_entry)
    await _safe_commit(session)
    return log_entry

async def log_failed_query(
    session: AsyncSession,
    tenant_id: int,
    query: str,
    intent: str,
    reason: str
) -> FailedQuery:
    failed_entry = FailedQuery(
        tenant_id=tenant_id,
        query=query,
        intent=intent,
        reason=reason
    )
    session.add(failed_entry)
    await _safe_commit(session)
    return failed_entry

async def log_feedback(
    session: AsyncSession,
    chat_id: int,
    tenant_id: int,
    user_question: str,
    answer: str,
    rating: str
) -> ChatFeedback:
    feedback_entry = ChatFeedback(
        chat_id=chat_id,
        tenant_id=tenant_id,
        user_question=user_question,
        answer=answer,
        rating=rating
    )
    session.add(feedback_entry)
    await _safe_commit(session)
    return feedback_entry

async def get_top_questions(session: AsyncSession, tenant_id: int, limit: int = 10) -> List[Dict[str, Any]]:
    # Most asked questions based on retrieval logs
    query = """
        SELECT query, COUNT(*) as count
        FROM retrieval_logs
        WHERE tenant_id = :tenant_id
        GROUP BY query
        ORDER BY count DESC, query ASC
        LIMIT :limit
    """
    result = await session.execute(text(query), {"tenant_id": tenant_id, "limit": limit})
    return [dict(row) for row in result.mappings().all()]

async def get_failed_queries(session: AsyncSession, tenant_id: int, limit: int = 50) -> List[Dict[str, Any]]:
    # Get details of failed queries
    query = """
        SELECT id, query, intent, reason, created_at
        FROM failed_queries
        WHERE tenant_id = :tenant_id
        ORDER BY created_at DESC
        LIMIT :limit
    """
    result = await session.execute(text(query), {"tenant_id": tenant_id, "limit": limit})
    return [
        {
            "id": row["id"],
            "query": row["query"],
            "intent": row["intent"],
            "reason": row["reason"],
            "created_at": row["created_at"].isoformat() if row["created_at"] else None
        }
        for row in result.mappings().all()
    ]

async def get_intent_distribution(session: AsyncSession, tenant_id: int) -> List[Dict[str, Any]]:
    # Count of each intent classification from retrieval logs
    query = """
        SELECT intent, COUNT(*) as count
        FROM retrieval_logs
        WHERE tenant_id = :tenant_id
        GROUP BY intent
        ORDER BY count DESC
    """
    result = await session.execute(text(query), {"tenant_id": tenant_id})
    return [dict(row) for row in result.mappings().all()]

async def get_feedback_summary(session: AsyncSession, tenant_id: int) -> Dict[str, Any]:
    # Ratio of helpful to not helpful feedback
    query = """
        SELECT 
            COUNT(CASE WHEN rating = 'helpful' THEN 1 END) as helpful_count,
            COUNT(CASE WHEN rating = 'not_helpful' THEN 1 END) as not_helpful_count,
            COUNT(*) as total_count
        FROM chat_feedback
        WHERE tenant_id = :tenant_id
    """
    result = await session.execute(text(query), {"tenant_id": tenant_id})
    row = result.mappings().first()
    if not row or row["total_count"] == 0:
        return {
            "helpful_count": 0,
            "not_helpful_count": 0,
            "ratio": 0.0
        }
    
    ratio = float(row["helpful_count"]) / float(row["total_count"])
    return {
        "helpful_count": row["helpful_count"],
        "not_helpful_count": row["not_helpful_count"],
        "ratio": round(ratio, 4)
    }

async def get_retrieval_performance(session: AsyncSession, tenant_id: int) -> Dict[str, Any]:
    # Average performance metrics and low confidence rates
    performance_query = """
        SELECT 
            AVG(retrieval_time) as avg_retrieval_time,
            AVG(embedding_time) as avg_embedding_time,
            AVG(llm_time) as avg_llm_time,
            AVG(total_time) as avg_total_time,
            COUNT(*) as total_logs,
            COUNT(CASE WHEN confidence = 'LOW' THEN 1 END) as low_confidence_count
        FROM retrieval_logs
        WHERE tenant_id = :tenant_id
    """
    perf_res = await session.execute(text(performance_query), {"tenant_id": tenant_id})
    perf_row = perf_res.mappings().first()

    failed_query = """
        SELECT COUNT(*) as failed_count
        FROM failed_queries
        WHERE tenant_id = :tenant_id
    """
    fail_res = await session.execute(text(failed_query), {"tenant_id": tenant_id})
    fail_row = fail_res.mappings().first()
    failed_count = fail_row["failed_count"] if fail_row else 0

    if not perf_row or perf_row["total_logs"] == 0:
        return {
            "avg_retrieval_time": 0.0,
            "avg_embedding_time": 0.0,
            "avg_llm_time": 0.0,
            "avg_total_time": 0.0,
            "low_confidence_percentage": 0.0,
            "failed_retrieval_count": failed_count
        }

    total_logs = perf_row["total_logs"]
    low_confidence_pct = (perf_row["low_confidence_count"] / total_logs) * 100.0

    return {
        "avg_retrieval_time": round(perf_row["avg_retrieval_time"] or 0.0, 4),
        "avg_embedding_time": round(perf_row["avg_embedding_time"] or 0.0, 4),
        "avg_llm_time": round(perf_row["avg_llm_time"] or 0.0, 4),
        "avg_total_time": round(perf_row["avg_total_time"] or 0.0, 4),
        "low_confidence_percentage": round(low_confidence_pct, 2),
        "failed_retrieval_count": failed_count
    }

async def get_knowledge_gaps(session: AsyncSession, tenant_id: int, limit: int = 10) -> List[Dict[str, Any]]:
    # Frequently asked questions that failed (LOW_CONFIDENCE, NO_DOCUMENT_FOUND, NO_RELEVANT_CHUNKS)
    query = """
        SELECT LOWER(query) as query, COUNT(*) as count
        FROM failed_queries
        WHERE tenant_id = :tenant_id
          AND reason IN ('NO_DOCUMENT_FOUND', 'LOW_CONFIDENCE', 'NO_RELEVANT_CHUNKS')
        GROUP BY LOWER(query)
        ORDER BY count DESC, query ASC
        LIMIT :limit
    """
    result = await session.execute(text(query), {"tenant_id": tenant_id, "limit": limit})
    return [dict(row) for row in result.mappings().all()]
