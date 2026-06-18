import pytest
from unittest.mock import AsyncMock, patch, MagicMock, ANY
from fastapi.testclient import TestClient
from main import app
from Utils import dependencies as deps
from schemas.chat import ChatResponse, ChatRequest, FeedbackRequest

# 1. Override dependencies for testing
async def override_current_tenant():
    return {"id": 1, "name": "Stanford University", "subdomain": "stanford", "is_active": True}

async def override_current_superuser():
    return {"id": 1, "email": "admin@stanford.edu", "full_name": "Stanford Admin", "is_active": True, "tenant_id": 1, "is_superuser": True}

async def override_non_admin_user():
    return {"id": 2, "email": "student@stanford.edu", "full_name": "Stanford Student", "is_active": True, "tenant_id": 1, "is_superuser": False}

# Helper to dynamically override user dependencies in test cases
client = TestClient(app)

# ----------------- PHASE 2.5 OBSERVABILITY & METRICS TESTS -----------------

@pytest.mark.asyncio
@patch("services.chat_service.ChatService.chat_with_bot")
async def test_chat_admin_debug_mode_success(mock_chat):
    """Test that admins can access debug mode and receive extra metadata."""
    mock_chat.return_value = {
        "session_id": "session-123",
        "answer": "Answer with debug info",
        "intent": "hostel",
        "confidence": "HIGH",
        "sources": [{"document": "hostel.pdf", "page": 2}],
        "message_id": 42,
        "retrieved_chunks": [{"id": 12, "text": "chunk text", "similarity": 0.91}],
        "documents": ["hostel.pdf"],
        "scores": [0.91]
    }

    # Override dependencies to make the caller a superuser/admin
    app.dependency_overrides[deps.get_current_tenant] = override_current_tenant
    
    # We patch jwt.decode and get_user_by_id for the optional admin dependency check
    with patch("jose.jwt.decode") as mock_jwt, \
         patch("database.user_repository.get_user_by_id", new_callable=AsyncMock) as mock_user_get:
        
        mock_jwt.return_value = {"sub": "1"}
        mock_user_get.return_value = {"id": 1, "email": "admin@stanford.edu", "is_superuser": True, "is_active": True}

        response = client.post(
            "/api/chat/",
            json={"message": "What is hostel mess policy?", "debug": True},
            headers={"X-Tenant": "stanford", "Authorization": "Bearer fake-admin-token"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["message_id"] == 42
        assert "retrieved_chunks" in data
        assert data["retrieved_chunks"][0]["id"] == 12
        assert data["documents"] == ["hostel.pdf"]
        assert data["scores"] == [0.91]
        mock_chat.assert_called_once_with(
            db=ANY,
            tenant_id=1,
            user_id=1,
            session_id=None,
            message="What is hostel mess policy?",
            debug=True
        )


@pytest.mark.asyncio
async def test_chat_admin_debug_mode_forbidden_for_students():
    """Test that students are blocked from passing debug=True."""
    # Override dependencies to represent a regular student user
    app.dependency_overrides[deps.get_current_tenant] = override_current_tenant
    
    with patch("jose.jwt.decode") as mock_jwt, \
         patch("database.user_repository.get_user_by_id", new_callable=AsyncMock) as mock_user_get:
        
        mock_jwt.return_value = {"sub": "2"}
        mock_user_get.return_value = {"id": 2, "email": "student@stanford.edu", "is_superuser": False, "is_active": True}

        response = client.post(
            "/api/chat/",
            json={"message": "What is hostel mess policy?", "debug": True},
            headers={"X-Tenant": "stanford", "Authorization": "Bearer student-token"}
        )

        assert response.status_code == 403
        assert "Debug mode is only accessible to admins" in response.json()["detail"]


@pytest.mark.asyncio
@patch("database.observability_repository.log_feedback", new_callable=AsyncMock)
async def test_submit_feedback_success(mock_log_feedback):
    """Test public feedback submission binds correct ratings, user message, and bot answer."""
    from models.chat_feedback import ChatFeedback
    mock_log_feedback.return_value = ChatFeedback(id=101)

    mock_bot_msg = MagicMock()
    mock_bot_msg.id = 42
    mock_bot_msg.role = "model"
    mock_bot_msg.message = "The hostel mess serves 3 meals a day."
    mock_bot_msg.session_id = "session-123"

    mock_user_msg = MagicMock()
    mock_user_msg.id = 41
    mock_user_msg.role = "user"
    mock_user_msg.message = "hostel food schedule?"

    mock_session = MagicMock()
    mock_session.tenant_id = 1

    app.dependency_overrides[deps.get_current_tenant] = override_current_tenant

    # Mock DB executions
    with patch("sqlalchemy.ext.asyncio.AsyncSession.execute") as mock_execute:
        # Mock results: 1. Bot Message query, 2. ChatSession query, 3. User Message query
        mock_result_bot = MagicMock()
        mock_result_bot.scalar_one_or_none.return_value = mock_bot_msg

        mock_result_sess = MagicMock()
        mock_result_sess.scalar_one_or_none.return_value = mock_session

        mock_result_user = MagicMock()
        mock_result_user.scalar_one_or_none.return_value = mock_user_msg

        mock_execute.side_effect = [mock_result_bot, mock_result_sess, mock_result_user]

        response = client.post(
            "/api/chat/feedback",
            json={"chat_id": 42, "rating": "helpful"},
            headers={"X-Tenant": "stanford"}
        )

        assert response.status_code == 200
        assert response.json() == {"status": "success", "feedback_id": 101}
        mock_log_feedback.assert_called_once_with(
            session=ANY,
            chat_id=42,
            tenant_id=1,
            user_question="hostel food schedule?",
            answer="The hostel mess serves 3 meals a day.",
            rating="helpful"
        )


@pytest.mark.asyncio
async def test_submit_feedback_tenant_isolation_enforcement():
    """Test feedback endpoint raises 403 if the chat session belongs to a different tenant."""
    mock_bot_msg = MagicMock()
    mock_bot_msg.id = 42
    mock_bot_msg.role = "model"
    mock_bot_msg.message = "The hostel mess serves 3 meals a day."
    mock_bot_msg.session_id = "session-123"

    # Session belongs to tenant 999 (different from override_current_tenant id 1)
    mock_session = MagicMock()
    mock_session.tenant_id = 999

    app.dependency_overrides[deps.get_current_tenant] = override_current_tenant

    with patch("sqlalchemy.ext.asyncio.AsyncSession.execute") as mock_execute:
        mock_result_bot = MagicMock()
        mock_result_bot.scalar_one_or_none.return_value = mock_bot_msg

        mock_result_sess = MagicMock()
        mock_result_sess.scalar_one_or_none.return_value = mock_session

        mock_execute.side_effect = [mock_result_bot, mock_result_sess]

        response = client.post(
            "/api/chat/feedback",
            json={"chat_id": 42, "rating": "helpful"},
            headers={"X-Tenant": "stanford"}
        )

        assert response.status_code == 403
        assert "Unauthorized access" in response.json()["detail"]


@pytest.mark.asyncio
@patch("database.observability_repository.get_top_questions", new_callable=AsyncMock)
@patch("database.observability_repository.get_failed_queries", new_callable=AsyncMock)
@patch("database.observability_repository.get_intent_distribution", new_callable=AsyncMock)
@patch("database.observability_repository.get_feedback_summary", new_callable=AsyncMock)
@patch("database.observability_repository.get_retrieval_performance", new_callable=AsyncMock)
@patch("database.observability_repository.get_knowledge_gaps", new_callable=AsyncMock)
async def test_analytics_dashboard_apis_admin_auth(
    mock_gaps, mock_perf, mock_feedback, mock_intent, mock_failed, mock_top
):
    """Test all analytics APIs return metrics correctly when superuser is authenticated."""
    # Setup mock return values
    mock_top.return_value = [{"query": "hostel fees", "count": 10}]
    mock_failed.return_value = [{"id": 1, "query": "unknown question", "reason": "LOW_CONFIDENCE"}]
    mock_intent.return_value = [{"intent": "hostel", "count": 25}]
    mock_feedback.return_value = {"helpful_count": 8, "not_helpful_count": 2, "ratio": 0.8}
    mock_perf.return_value = {
        "avg_retrieval_time": 0.05,
        "avg_embedding_time": 0.02,
        "avg_llm_time": 0.45,
        "avg_total_time": 0.52,
        "low_confidence_percentage": 15.5,
        "failed_retrieval_count": 3
    }
    mock_gaps.return_value = [{"query": "hostel fees", "count": 42}]

    app.dependency_overrides[deps.get_current_tenant] = override_current_tenant
    app.dependency_overrides[deps.get_current_superuser] = override_current_superuser

    headers = {"X-Tenant": "stanford"}

    # 1. Top Questions
    response = client.get("/api/chat/analytics/top-questions?limit=5", headers=headers)
    assert response.status_code == 200
    assert response.json() == [{"query": "hostel fees", "count": 10}]
    mock_top.assert_called_once_with(ANY, 1, 5)

    # 2. Failed Queries
    response = client.get("/api/chat/analytics/failed-queries?limit=10", headers=headers)
    assert response.status_code == 200
    assert response.json() == [{"id": 1, "query": "unknown question", "reason": "LOW_CONFIDENCE"}]
    mock_failed.assert_called_once_with(ANY, 1, 10)

    # 3. Intent Distribution
    response = client.get("/api/chat/analytics/intent-distribution", headers=headers)
    assert response.status_code == 200
    assert response.json() == [{"intent": "hostel", "count": 25}]
    mock_intent.assert_called_once_with(ANY, 1)

    # 4. Feedback Summary
    response = client.get("/api/chat/analytics/feedback-summary", headers=headers)
    assert response.status_code == 200
    assert response.json() == {"helpful_count": 8, "not_helpful_count": 2, "ratio": 0.8}
    mock_feedback.assert_called_once_with(ANY, 1)

    # 5. Retrieval Performance
    response = client.get("/api/chat/analytics/retrieval-performance", headers=headers)
    assert response.status_code == 200
    assert response.json()["avg_total_time"] == 0.52
    assert response.json()["low_confidence_percentage"] == 15.5
    mock_perf.assert_called_once_with(ANY, 1)

    # 6. Knowledge Gaps
    response = client.get("/api/chat/analytics/knowledge-gaps?limit=5", headers=headers)
    assert response.status_code == 200
    assert response.json() == [{"query": "hostel fees", "count": 42}]
    mock_gaps.assert_called_once_with(ANY, 1, 5)
