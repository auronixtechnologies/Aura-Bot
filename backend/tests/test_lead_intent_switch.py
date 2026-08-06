import pytest
import json
from unittest.mock import AsyncMock, patch, MagicMock
from services.chat_service import ChatService

@pytest.mark.asyncio
@patch("database.chat_repository.get_chat_session", new_callable=AsyncMock)
@patch("database.visitor_repository.get_visitor", new_callable=AsyncMock)
@patch("database.chat_repository.update_chat_session_lead_state", new_callable=AsyncMock)
@patch("database.chat_repository.create_chat_message", new_callable=AsyncMock)
@patch("database.observability_repository.log_retrieval", new_callable=AsyncMock)
@patch("services.cache_service.CacheService.get_response", new_callable=AsyncMock)
@patch("services.hybrid_retrieval_service.HybridRetrievalService.retrieve_chunks", new_callable=AsyncMock)
@patch("services.gemini_service.GeminiService.generate_answer", new_callable=AsyncMock)
async def test_lead_state_intent_switch_clears_lead_state(
    mock_generate, mock_retrieve, mock_cache, mock_obs, mock_create_msg, mock_update_lead, mock_get_visitor, mock_get_session
):
    db_mock = MagicMock()
    session_id = "test-session-1"
    visitor_id = "test-visitor-1"

    # Set active lead state where collecting is "name"
    active_lead_state = json.dumps({
        "type": "lead",
        "status": "collecting",
        "collecting": "name",
        "trigger_intent": "admissions"
    })
    
    mock_get_session.return_value = {
        "id": session_id,
        "tenant_id": 1,
        "visitor_id": visitor_id,
        "lead_state": active_lead_state
    }
    mock_get_visitor.return_value = {"id": visitor_id, "tenant_id": 1}
    mock_cache.return_value = None
    mock_retrieve.return_value = (
        [{"id": "c1", "document_name": "CSE_Brochure.pdf", "page_number": 1, "chunk_text": "CSE details", "similarity": 0.85}],
        {"embedding_time": 0.01, "retrieval_time": 0.01, "max_vector_score": 0.85, "max_fts_score": 0.0}
    )
    mock_generate.return_value = "Computer Science and Engineering offers AI, ML, and Data Science."
    mock_create_msg.return_value = {"id": 100}

    # User enters a question "Tell me more about CSE" instead of a name
    res = await ChatService.chat_with_bot(
        db=db_mock,
        tenant_id=1,
        user_id=None,
        session_id=session_id,
        message="Tell me more about CSE",
        visitor_id=visitor_id
    )

    # Verify that update_chat_session_lead_state was called to clear lead_state (None)
    mock_update_lead.assert_called_with(db_mock, session_id, None)
    # Verify that bot answered the RAG query about CSE instead of treating it as name
    assert "Computer Science" in res["answer"] or "CSE" in res["answer"]


@pytest.mark.asyncio
@patch("database.chat_repository.get_chat_session", new_callable=AsyncMock)
@patch("database.visitor_repository.get_visitor", new_callable=AsyncMock)
@patch("database.chat_repository.update_chat_session_lead_state", new_callable=AsyncMock)
@patch("database.chat_repository.create_chat_message", new_callable=AsyncMock)
@patch("database.observability_repository.log_retrieval", new_callable=AsyncMock)
async def test_lead_state_cancellation(
    mock_obs, mock_create_msg, mock_update_lead, mock_get_visitor, mock_get_session
):
    db_mock = MagicMock()
    session_id = "test-session-2"
    visitor_id = "test-visitor-2"

    active_lead_state = json.dumps({
        "type": "lead",
        "status": "collecting",
        "collecting": "name",
        "trigger_intent": "admissions"
    })
    
    mock_get_session.return_value = {
        "id": session_id,
        "tenant_id": 1,
        "visitor_id": visitor_id,
        "lead_state": active_lead_state
    }
    mock_get_visitor.return_value = {"id": visitor_id, "tenant_id": 1}
    mock_create_msg.return_value = {"id": 101}

    # User types "cancel"
    res = await ChatService.chat_with_bot(
        db=db_mock,
        tenant_id=1,
        user_id=None,
        session_id=session_id,
        message="cancel",
        visitor_id=visitor_id
    )

    mock_update_lead.assert_called_with(db_mock, session_id, None)
    assert "cancelled" in res["answer"].lower()
