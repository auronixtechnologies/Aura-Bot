"""
test_api_validation.py
======================
Comprehensive API + Pydantic validation tests for every route in AuraBot.
Tests run without the UI — all external services (DB, Gemini, Redis) are
mocked so they work in isolation:

    cd backend
    pytest tests/test_api_validation.py -v

NOTES ON MOCK STRATEGY:
  - Use `types.SimpleNamespace` instead of `MagicMock` for ORM response
    objects. MagicMock's `name` constructor parameter is special (it sets
    the mock's display name, NOT the attribute), so `mock.name` would
    return another MagicMock. SimpleNamespace handles attribute access
    correctly for Pydantic's `from_attributes=True` serialization.

  - All @patch decorators are applied directly on test methods. The mock
    argument is the last positional arg (before pytest fixtures), following
    the standard unittest.mock convention.

Coverage
--------
1. Health check
2. Auth          — login, register (valid + invalid payloads)
3. Tenants       — full CRUD + activate/deactivate + subdomain lookup
4. Documents     — upload, list, delete
5. Chat          — message validation, feedback enum, history
6. Analytics     — all 6 analytics endpoints (superuser auth)
7. Admissions    — ticket + lead CRUD with Pydantic enforcement
8. Pydantic      — rejection tests for bad field values
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch, ANY
from types import SimpleNamespace
from datetime import datetime


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

TENANT_HEADER = {"X-Tenant": "studyworld"}


def _now():
    return datetime(2026, 7, 7, 12, 0, 0)


def _tenant_ns(**kwargs):
    """SimpleNamespace for a Tenant ORM object (has a `name` field)."""
    defaults = dict(id=1, name="Study World", subdomain="studyworld", is_active=True, is_deleted=False)
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


def _lead_ns(**kwargs):
    """SimpleNamespace for a StudentLead ORM object (has a `name` field)."""
    defaults = dict(
        id=1, tenant_id=1, name="Akash", email="akash@g.com",
        mobile="9876543210", interested_course="CS", city=None,
        source="chatbot", lead_status="NEW", lead_score="HIGH",
        created_at=_now()
    )
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


def _ticket_ns(**kwargs):
    """SimpleNamespace for a SupportTicket ORM object."""
    defaults = dict(
        id=1, tenant_id=1, student_name="Riya Kumar", email="riya@c.com",
        phone="9876543210", issue_category="Admissions",
        issue_summary="Need status", status="OPEN",
        assigned_to=None, chat_transcript=None, created_at=_now()
    )
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


def _user_ns(**kwargs):
    """SimpleNamespace for a User ORM object."""
    defaults = dict(
        id=10, email="newuser@college.edu", full_name="New User",
        is_active=True, is_superuser=False, tenant_id=1
    )
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


def _doc_ns(**kwargs):
    """SimpleNamespace for a KnowledgeDocument ORM object."""
    defaults = dict(
        id=1, tenant_id=1, file_name="brochure.pdf",
        file_type="pdf", upload_status="pending", created_at=_now()
    )
    defaults.update(kwargs)
    return SimpleNamespace(**defaults)


# ===========================================================================
# 1. HEALTH CHECK
# ===========================================================================

class TestHealthCheck:
    def test_health_endpoint_returns_ok(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


# ===========================================================================
# 2. AUTH
# ===========================================================================

class TestAuthRoutes:

    @patch("services.auth_service.AuthService.register_new_user", new_callable=AsyncMock)
    def test_register_valid_user(self, mock_register, client):
        """POST /api/auth/register — valid payload passes Pydantic and creates user."""
        mock_register.return_value = _user_ns()
        payload = {
            "email": "newuser@college.edu",
            "password": "securepassword123",
            "full_name": "New User",
            "is_superuser": False,
            "tenant_id": 1
        }
        response = client.post("/api/auth/register", json=payload)
        assert response.status_code == 200
        assert response.json()["email"] == "newuser@college.edu"
        mock_register.assert_called_once()

    def test_register_invalid_email_rejected_by_pydantic(self, client):
        """POST /api/auth/register — invalid email format must return 422."""
        payload = {"email": "not-an-email", "password": "secret123"}
        response = client.post("/api/auth/register", json=payload)
        assert response.status_code == 422
        errors = response.json()["detail"]
        assert any("email" in str(e).lower() for e in errors)

    def test_register_missing_password_rejected(self, client):
        """POST /api/auth/register — missing password must return 422."""
        payload = {"email": "someone@college.edu"}
        response = client.post("/api/auth/register", json=payload)
        assert response.status_code == 422

    @patch("services.auth_service.AuthService.authenticate_user", new_callable=AsyncMock)
    def test_login_valid_form_data(self, mock_auth, client):
        """POST /api/auth/login — OAuth2PasswordRequestForm with valid creds."""
        mock_auth.return_value = {"access_token": "fake-jwt-token", "token_type": "bearer"}
        response = client.post(
            "/api/auth/login",
            data={"username": "admin@college.edu", "password": "admin123"},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert response.status_code == 200
        assert response.json()["token_type"] == "bearer"

    def test_login_missing_username_rejected(self, client):
        """POST /api/auth/login — missing username must return 422."""
        response = client.post(
            "/api/auth/login",
            data={"password": "admin123"},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert response.status_code == 422


# ===========================================================================
# 3. TENANTS
# ===========================================================================

class TestTenantRoutes:

    @patch("services.tenant_service.TenantService.create_new_tenant", new_callable=AsyncMock)
    def test_create_tenant_valid(self, mock_create, admin_client):
        """POST /api/tenants/ — superuser can create a tenant."""
        mock_create.return_value = _tenant_ns(id=5, name="New College", subdomain="newcollege")
        payload = {"name": "New College", "subdomain": "newcollege"}
        response = admin_client.post("/api/tenants/", json=payload)
        assert response.status_code == 200
        assert response.json()["subdomain"] == "newcollege"
        assert response.json()["name"] == "New College"

    def test_create_tenant_missing_name_rejected(self, admin_client):
        """POST /api/tenants/ — missing name must return 422."""
        payload = {"subdomain": "newcollege"}
        response = admin_client.post("/api/tenants/", json=payload)
        assert response.status_code == 422

    def test_create_tenant_missing_subdomain_rejected(self, admin_client):
        """POST /api/tenants/ — missing subdomain must return 422."""
        payload = {"name": "New College"}
        response = admin_client.post("/api/tenants/", json=payload)
        assert response.status_code == 422

    @patch("services.tenant_service.TenantService.list_tenants", new_callable=AsyncMock)
    def test_list_tenants(self, mock_list, admin_client):
        """GET /api/tenants/ — returns list of tenants for superuser."""
        mock_list.return_value = [
            _tenant_ns(id=1, name="College A", subdomain="collegea"),
            _tenant_ns(id=2, name="College B", subdomain="collegeb", is_active=False),
        ]
        response = admin_client.get("/api/tenants/")
        assert response.status_code == 200
        assert len(response.json()) == 2
        assert response.json()[0]["name"] == "College A"

    @patch("services.tenant_service.TenantService.toggle_tenant_status", new_callable=AsyncMock)
    def test_activate_tenant(self, mock_toggle, admin_client):
        """PUT /api/tenants/{id}/activate — superuser can activate a tenant."""
        mock_toggle.return_value = _tenant_ns(is_active=True)
        response = admin_client.put("/api/tenants/1/activate")
        assert response.status_code == 200
        assert response.json()["is_active"] is True
        mock_toggle.assert_called_once_with(ANY, 1, True)

    @patch("services.tenant_service.TenantService.toggle_tenant_status", new_callable=AsyncMock)
    def test_deactivate_tenant(self, mock_toggle, admin_client):
        """PUT /api/tenants/{id}/deactivate — superuser can deactivate a tenant."""
        mock_toggle.return_value = _tenant_ns(is_active=False)
        response = admin_client.put("/api/tenants/1/deactivate")
        assert response.status_code == 200
        assert response.json()["is_active"] is False
        mock_toggle.assert_called_once_with(ANY, 1, False)

    @patch("services.tenant_service.TenantService.remove_tenant", new_callable=AsyncMock)
    def test_delete_tenant(self, mock_remove, admin_client):
        """DELETE /api/tenants/{id} — superuser can delete a tenant."""
        mock_remove.return_value = None
        response = admin_client.delete("/api/tenants/1")
        assert response.status_code == 204

    @patch("database.tenant_repository.get_tenant_by_subdomain", new_callable=AsyncMock)
    def test_get_tenant_by_subdomain_found(self, mock_get, client):
        """GET /api/tenants/by-subdomain/{subdomain} — public endpoint returns tenant info."""
        mock_get.return_value = {
            "id": 1, "name": "Study World", "subdomain": "studyworld",
            "is_active": True, "is_deleted": False
        }
        response = client.get("/api/tenants/by-subdomain/studyworld")
        assert response.status_code == 200
        assert response.json()["subdomain"] == "studyworld"

    @patch("database.tenant_repository.get_tenant_by_subdomain", new_callable=AsyncMock)
    def test_get_tenant_by_subdomain_not_found(self, mock_get, client):
        """GET /api/tenants/by-subdomain/{subdomain} — raises 404 for unknown subdomain."""
        mock_get.return_value = None
        response = client.get("/api/tenants/by-subdomain/doesnotexist")
        assert response.status_code == 404


# ===========================================================================
# 4. DOCUMENTS
# ===========================================================================

class TestDocumentRoutes:

    @patch("services.document_service.DocumentService.upload_document", new_callable=AsyncMock)
    def test_upload_document_success(self, mock_upload, staff_client):
        """POST /api/documents/upload — valid file upload returns 201 with DocumentResponse."""
        mock_upload.return_value = _doc_ns()
        response = staff_client.post(
            "/api/documents/upload",
            files={"file": ("brochure.pdf", b"%PDF-1.4 content", "application/pdf")},
            headers=TENANT_HEADER
        )
        assert response.status_code == 201
        data = response.json()
        assert data["file_name"] == "brochure.pdf"
        assert data["upload_status"] == "pending"

    def test_upload_document_no_auth_rejected(self, no_tenant_client):
        """POST /api/documents/upload — endpoint requires Bearer auth.
        With no token present, OAuth2PasswordBearer fires first and returns
        401 Unauthorized before the tenant check (400) is ever reached.
        This is the correct precedence: auth gates the endpoint before
        the application-layer tenant check.
        """
        response = no_tenant_client.post(
            "/api/documents/upload",
            files={"file": ("doc.pdf", b"content", "application/pdf")},
        )
        assert response.status_code == 401

    @patch("services.document_service.DocumentService.list_documents", new_callable=AsyncMock)
    def test_list_documents(self, mock_list, staff_client):
        """GET /api/documents/ — returns list of documents for the tenant."""
        mock_list.return_value = [_doc_ns(upload_status="completed")]
        response = staff_client.get("/api/documents/", headers=TENANT_HEADER)
        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["upload_status"] == "completed"

    @patch("services.document_service.DocumentService.delete_document", new_callable=AsyncMock)
    def test_delete_document_success(self, mock_delete, staff_client):
        """DELETE /api/documents/{id} — deletes document and returns 204."""
        mock_delete.return_value = True
        response = staff_client.delete("/api/documents/1", headers=TENANT_HEADER)
        assert response.status_code == 204

    @patch("services.document_service.DocumentService.delete_document", new_callable=AsyncMock)
    def test_delete_document_not_found(self, mock_delete, staff_client):
        """DELETE /api/documents/{id} — returns 404 when document doesn't exist."""
        mock_delete.return_value = False
        response = staff_client.delete("/api/documents/9999", headers=TENANT_HEADER)
        assert response.status_code == 404


# ===========================================================================
# 5. CHAT
# ===========================================================================

class TestChatRoutes:

    @patch("services.chat_service.ChatService.chat_with_bot", new_callable=AsyncMock)
    def test_chat_valid_message(self, mock_chat, tenant_client):
        """POST /api/chat/ — valid message returns ChatResponse structure."""
        mock_chat.return_value = {
            "session_id": "sess-001",
            "answer": "The fees are 50,000 per year.",
            "intent": "fees",
            "confidence": "HIGH",
            "sources": [{"document": "fees.pdf", "page": 3}],
            "message_id": 11,
            "retrieved_chunks": None,
            "documents": None,
            "scores": None
        }
        response = tenant_client.post(
            "/api/chat/",
            json={"message": "What are the fees?"},
            headers=TENANT_HEADER
        )
        assert response.status_code == 200
        data = response.json()
        assert data["session_id"] == "sess-001"
        assert data["intent"] == "fees"
        assert data["confidence"] == "HIGH"
        assert len(data["sources"]) == 1
        assert data["sources"][0]["document"] == "fees.pdf"

    def test_chat_missing_message_field_rejected(self, tenant_client):
        """POST /api/chat/ — missing required 'message' field returns 422."""
        response = tenant_client.post(
            "/api/chat/",
            json={"session_id": "sess-001"},
            headers=TENANT_HEADER
        )
        assert response.status_code == 422

    def test_chat_no_tenant_rejected(self, no_tenant_client):
        """POST /api/chat/ — missing tenant returns 400."""
        response = no_tenant_client.post(
            "/api/chat/",
            json={"message": "hello"},
        )
        assert response.status_code == 400
        assert "X-Tenant" in response.json()["detail"]

    @patch("services.chat_service.ChatService.get_history", new_callable=AsyncMock)
    def test_get_chat_history(self, mock_history, tenant_client):
        """GET /api/chat/history — returns list of ChatMessageResponse objects."""
        mock_history.return_value = [
            {"id": 1, "session_id": "sess-001", "role": "user",
             "message": "hi", "intent": None, "created_at": _now()},
            {"id": 2, "session_id": "sess-001", "role": "model",
             "message": "Hello!", "intent": "general_faq", "created_at": _now()},
        ]
        response = tenant_client.get(
            "/api/chat/history?session_id=sess-001",
            headers=TENANT_HEADER
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        assert data[0]["role"] == "user"
        assert data[1]["role"] == "model"

    def test_chat_history_missing_session_id_rejected(self, tenant_client):
        """GET /api/chat/history — missing ?session_id= returns 422."""
        response = tenant_client.get("/api/chat/history", headers=TENANT_HEADER)
        assert response.status_code == 422

    def test_feedback_missing_chat_id_rejected(self, tenant_client):
        """POST /api/chat/feedback — missing chat_id returns 422."""
        response = tenant_client.post(
            "/api/chat/feedback",
            json={"rating": "helpful"},
            headers=TENANT_HEADER
        )
        assert response.status_code == 422

    def test_feedback_missing_rating_rejected(self, tenant_client):
        """POST /api/chat/feedback — missing rating returns 422."""
        response = tenant_client.post(
            "/api/chat/feedback",
            json={"chat_id": 42},
            headers=TENANT_HEADER
        )
        assert response.status_code == 422

    def test_feedback_wrong_type_chat_id_rejected(self, tenant_client):
        """POST /api/chat/feedback — chat_id must be int, not string."""
        response = tenant_client.post(
            "/api/chat/feedback",
            json={"chat_id": "not-an-int", "rating": "helpful"},
            headers=TENANT_HEADER
        )
        assert response.status_code == 422

    @patch("services.chat_service.ChatService.chat_with_bot", new_callable=AsyncMock)
    def test_chat_optional_debug_field_accepted(self, mock_chat, tenant_client):
        """POST /api/chat/ — optional debug field does not cause 422."""
        mock_chat.return_value = {
            "session_id": "s", "answer": "a", "intent": "i",
            "confidence": "HIGH", "sources": [], "message_id": 1,
            "retrieved_chunks": None, "documents": None, "scores": None
        }
        response = tenant_client.post(
            "/api/chat/",
            json={"message": "test", "debug": False},
            headers=TENANT_HEADER
        )
        assert response.status_code == 200


# ===========================================================================
# 6. ANALYTICS ENDPOINTS
# ===========================================================================

class TestAnalyticsRoutes:
    """All analytics routes require Superuser + Tenant headers."""

    @patch("database.observability_repository.get_top_questions", new_callable=AsyncMock)
    def test_top_questions(self, mock_fn, admin_client):
        """GET /api/chat/analytics/top-questions — returns top question list."""
        mock_fn.return_value = [{"query": "hostel fees", "count": 15}]
        response = admin_client.get(
            "/api/chat/analytics/top-questions?limit=5",
            headers=TENANT_HEADER
        )
        assert response.status_code == 200
        assert response.json()[0]["count"] == 15

    @patch("database.observability_repository.get_failed_queries", new_callable=AsyncMock)
    def test_failed_queries(self, mock_fn, admin_client):
        """GET /api/chat/analytics/failed-queries — returns failed query log."""
        mock_fn.return_value = [{"id": 1, "query": "unknown", "reason": "LOW_CONFIDENCE"}]
        response = admin_client.get(
            "/api/chat/analytics/failed-queries?limit=10",
            headers=TENANT_HEADER
        )
        assert response.status_code == 200
        assert response.json()[0]["reason"] == "LOW_CONFIDENCE"

    @patch("database.observability_repository.get_intent_distribution", new_callable=AsyncMock)
    def test_intent_distribution(self, mock_fn, admin_client):
        """GET /api/chat/analytics/intent-distribution — returns intent counts."""
        mock_fn.return_value = [
            {"intent": "fees", "count": 40},
            {"intent": "hostel", "count": 25}
        ]
        response = admin_client.get(
            "/api/chat/analytics/intent-distribution",
            headers=TENANT_HEADER
        )
        assert response.status_code == 200
        assert len(response.json()) == 2

    @patch("database.observability_repository.get_feedback_summary", new_callable=AsyncMock)
    def test_feedback_summary(self, mock_fn, admin_client):
        """GET /api/chat/analytics/feedback-summary — returns helpfulness metrics."""
        mock_fn.return_value = {"helpful_count": 80, "not_helpful_count": 20, "ratio": 0.8}
        response = admin_client.get(
            "/api/chat/analytics/feedback-summary",
            headers=TENANT_HEADER
        )
        assert response.status_code == 200
        data = response.json()
        assert data["helpful_count"] == 80
        assert data["ratio"] == 0.8

    @patch("database.observability_repository.get_retrieval_performance", new_callable=AsyncMock)
    def test_retrieval_performance(self, mock_fn, admin_client):
        """GET /api/chat/analytics/retrieval-performance — returns latency metrics."""
        mock_fn.return_value = {
            "avg_retrieval_time": 0.05,
            "avg_embedding_time": 0.02,
            "avg_llm_time": 0.45,
            "avg_total_time": 0.52,
            "low_confidence_percentage": 12.0,
            "failed_retrieval_count": 3
        }
        response = admin_client.get(
            "/api/chat/analytics/retrieval-performance",
            headers=TENANT_HEADER
        )
        assert response.status_code == 200
        assert response.json()["avg_total_time"] == 0.52

    @patch("database.observability_repository.get_knowledge_gaps", new_callable=AsyncMock)
    def test_knowledge_gaps(self, mock_fn, admin_client):
        """GET /api/chat/analytics/knowledge-gaps — returns unanswered query clusters."""
        mock_fn.return_value = [{"query": "scholarship amount", "count": 8}]
        response = admin_client.get(
            "/api/chat/analytics/knowledge-gaps?limit=5",
            headers=TENANT_HEADER
        )
        assert response.status_code == 200
        assert response.json()[0]["query"] == "scholarship amount"


# ===========================================================================
# 7. ADMISSIONS — TICKETS
# ===========================================================================

class TestTicketRoutes:

    @patch("database.admissions_repository.create_ticket", new_callable=AsyncMock)
    def test_create_ticket_valid(self, mock_create, tenant_client):
        """POST /api/tickets — valid payload creates ticket, returns 201."""
        mock_create.return_value = _ticket_ns()
        payload = {
            "student_name": "Riya Kumar",
            "email": "riya@college.edu",
            "phone": "9876543210",
            "issue_category": "Admissions",
            "issue_summary": "Need application status"
        }
        response = tenant_client.post("/api/tickets", json=payload, headers=TENANT_HEADER)
        assert response.status_code == 201
        data = response.json()
        assert data["student_name"] == "Riya Kumar"
        assert data["status"] == "OPEN"

    def test_create_ticket_missing_student_name_rejected(self, tenant_client):
        """POST /api/tickets — missing required student_name returns 422."""
        payload = {
            "email": "riya@college.edu",
            "phone": "9876543210",
            "issue_category": "Hostel",
            "issue_summary": "Room leak issue"
        }
        response = tenant_client.post("/api/tickets", json=payload, headers=TENANT_HEADER)
        assert response.status_code == 422

    def test_create_ticket_missing_issue_summary_rejected(self, tenant_client):
        """POST /api/tickets — missing required issue_summary returns 422."""
        payload = {
            "student_name": "Riya",
            "email": "riya@college.edu",
            "phone": "9876543210",
            "issue_category": "Hostel"
        }
        response = tenant_client.post("/api/tickets", json=payload, headers=TENANT_HEADER)
        assert response.status_code == 422

    def test_create_ticket_missing_phone_rejected(self, tenant_client):
        """POST /api/tickets — missing required phone returns 422."""
        payload = {
            "student_name": "Riya",
            "email": "riya@college.edu",
            "issue_category": "Hostel",
            "issue_summary": "Room issue"
        }
        response = tenant_client.post("/api/tickets", json=payload, headers=TENANT_HEADER)
        assert response.status_code == 422

    @patch("database.admissions_repository.get_tickets", new_callable=AsyncMock)
    def test_get_tickets(self, mock_get, staff_client):
        """GET /api/tickets — admin user gets full ticket list."""
        mock_get.return_value = [_ticket_ns()]
        response = staff_client.get("/api/tickets", headers=TENANT_HEADER)
        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["status"] == "OPEN"

    @patch("database.admissions_repository.get_open_tickets", new_callable=AsyncMock)
    def test_get_open_tickets(self, mock_get, staff_client):
        """GET /api/tickets/open — returns only open tickets."""
        mock_get.return_value = []
        response = staff_client.get("/api/tickets/open", headers=TENANT_HEADER)
        assert response.status_code == 200
        assert response.json() == []

    @patch("database.admissions_repository.update_ticket", new_callable=AsyncMock)
    def test_update_ticket_valid(self, mock_update, staff_client):
        """PUT /api/tickets/{id} — update ticket status."""
        mock_update.return_value = _ticket_ns(status="RESOLVED")
        response = staff_client.put(
            "/api/tickets/1",
            json={"status": "RESOLVED"},
            headers=TENANT_HEADER
        )
        assert response.status_code == 200
        assert response.json()["status"] == "RESOLVED"

    @patch("database.admissions_repository.update_ticket", new_callable=AsyncMock)
    def test_update_ticket_not_found(self, mock_update, staff_client):
        """PUT /api/tickets/{id} — 404 when ticket doesn't exist."""
        mock_update.return_value = None
        response = staff_client.put(
            "/api/tickets/9999",
            json={"status": "RESOLVED"},
            headers=TENANT_HEADER
        )
        assert response.status_code == 404

    def test_update_ticket_wrong_type_assigned_to_rejected(self, staff_client):
        """PUT /api/tickets/{id} — assigned_to must be int, not string."""
        response = staff_client.put(
            "/api/tickets/1",
            json={"assigned_to": "not-an-int"},
            headers=TENANT_HEADER
        )
        assert response.status_code == 422


# ===========================================================================
# 8. ADMISSIONS — LEADS
# ===========================================================================

class TestLeadRoutes:

    @patch("database.admissions_repository.get_leads", new_callable=AsyncMock)
    def test_get_leads(self, mock_get, staff_client):
        """GET /api/leads — returns list of student leads."""
        mock_get.return_value = [_lead_ns()]
        response = staff_client.get("/api/leads", headers=TENANT_HEADER)
        assert response.status_code == 200
        assert response.json()[0]["lead_status"] == "NEW"
        assert response.json()[0]["name"] == "Akash"

    @patch("database.admissions_repository.get_high_priority_leads", new_callable=AsyncMock)
    def test_get_high_priority_leads(self, mock_get, staff_client):
        """GET /api/leads/high-priority — returns only HIGH score leads."""
        mock_get.return_value = []
        response = staff_client.get("/api/leads/high-priority", headers=TENANT_HEADER)
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    @patch("database.admissions_repository.update_lead_status", new_callable=AsyncMock)
    def test_update_lead_status(self, mock_update, staff_client):
        """PUT /api/leads/{id} — update lead status."""
        mock_update.return_value = _lead_ns(lead_status="CONTACTED")
        response = staff_client.put(
            "/api/leads/1",
            json={"lead_status": "CONTACTED", "lead_score": "HIGH"},
            headers=TENANT_HEADER
        )
        assert response.status_code == 200
        assert response.json()["lead_status"] == "CONTACTED"

    @patch("database.admissions_repository.update_lead_status", new_callable=AsyncMock)
    def test_update_lead_not_found(self, mock_update, staff_client):
        """PUT /api/leads/{id} — 404 when lead doesn't exist."""
        mock_update.return_value = None
        response = staff_client.put(
            "/api/leads/9999",
            json={"lead_status": "CONTACTED"},
            headers=TENANT_HEADER
        )
        assert response.status_code == 404

    def test_update_lead_wrong_type_lead_score_rejected(self, staff_client):
        """PUT /api/leads/{id} — lead_score must be str, not int."""
        response = staff_client.put(
            "/api/leads/1",
            json={"lead_score": 999},
            headers=TENANT_HEADER
        )
        assert response.status_code == 422


# ===========================================================================
# 9. ADMISSIONS — FOLLOWUPS & CONVERSION FUNNEL
# ===========================================================================

class TestAdmissionsAnalytics:

    @patch("database.admissions_repository.get_pending_followups", new_callable=AsyncMock)
    def test_get_followups(self, mock_fn, staff_client):
        """GET /api/followups — returns pending follow-up leads."""
        mock_fn.return_value = [{"id": 1, "name": "Lead A", "email": "a@b.com"}]
        response = staff_client.get("/api/followups", headers=TENANT_HEADER)
        assert response.status_code == 200
        assert response.json()[0]["name"] == "Lead A"

    @patch("database.admissions_repository.get_conversion_funnel", new_callable=AsyncMock)
    def test_get_conversion_funnel(self, mock_fn, staff_client):
        """GET /api/conversion-funnel — returns funnel metrics."""
        mock_fn.return_value = {
            "funnel": {"visitors": 1000, "leads": 50},
            "metrics": {"total_leads": 50, "conversion_rate": 5.0}
        }
        response = staff_client.get("/api/conversion-funnel", headers=TENANT_HEADER)
        assert response.status_code == 200
        assert response.json()["metrics"]["conversion_rate"] == 5.0


# ===========================================================================
# 10. PYDANTIC VALIDATION BOUNDARY TESTS
# ===========================================================================

class TestPydanticValidationBoundaries:
    """
    Tests focused on schema-level validation boundaries.
    Some tests DOCUMENT current known gaps (marked with # GAP).
    """

    def test_chat_request_session_id_accepts_none(self, tenant_client):
        """ChatRequest.session_id is Optional[str] — None/omitted should be accepted."""
        with patch("services.chat_service.ChatService.chat_with_bot", new_callable=AsyncMock) as mock:
            mock.return_value = {
                "session_id": "new-sess", "answer": "a", "intent": "i",
                "confidence": "HIGH", "sources": [], "message_id": 1,
                "retrieved_chunks": None, "documents": None, "scores": None
            }
            response = tenant_client.post(
                "/api/chat/",
                json={"message": "hello", "session_id": None},
                headers=TENANT_HEADER
            )
            assert response.status_code == 200

    @patch("services.chat_service.ChatService.chat_with_bot", new_callable=AsyncMock)
    def test_chat_request_debug_defaults_to_false(self, mock_chat, tenant_client):
        """ChatRequest.debug defaults to False when omitted."""
        mock_chat.return_value = {
            "session_id": "s", "answer": "a", "intent": "i",
            "confidence": "HIGH", "sources": [], "message_id": 1,
            "retrieved_chunks": None, "documents": None, "scores": None
        }
        response = tenant_client.post(
            "/api/chat/",
            json={"message": "hello"},
            headers=TENANT_HEADER
        )
        assert response.status_code == 200
        call_kwargs = mock_chat.call_args.kwargs
        assert call_kwargs.get("debug") is False

    def test_user_create_email_validates_format(self, client):
        """UserCreate.email uses EmailStr — malformed email must return 422."""
        payload = {"email": "BAD@@EMAIL", "password": "password123"}
        response = client.post("/api/auth/register", json=payload)
        assert response.status_code == 422
        errors = response.json()["detail"]
        field_paths = [".".join(str(x) for x in e.get("loc", [])) for e in errors]
        assert any("email" in p for p in field_paths)

    def test_ticket_create_email_is_plain_string_not_emailstr(self, tenant_client):
        """
        TicketCreate.email uses EmailStr.
        Verify that an invalid email format yields a 422 validation error.
        """
        response = tenant_client.post(
            "/api/tickets",
            json={
                "student_name": "X",
                "email": "not-real-email",
                "phone": "111",
                "issue_category": "Hostel",
                "issue_summary": "Some issue"
            },
            headers=TENANT_HEADER
        )
        assert response.status_code == 422

    def test_lead_update_all_optional_fields_empty_payload_accepted(self, staff_client):
        """LeadUpdate — empty payload {} is valid since all fields are Optional."""
        with patch("database.admissions_repository.update_lead_status", new_callable=AsyncMock) as mock:
            mock.return_value = _lead_ns()
            response = staff_client.put(
                "/api/leads/1",
                json={},
                headers=TENANT_HEADER
            )
            assert response.status_code == 200

    def test_ticket_update_all_optional_fields_empty_payload_accepted(self, staff_client):
        """TicketUpdate — empty payload {} is valid since all fields are Optional."""
        with patch("database.admissions_repository.update_ticket", new_callable=AsyncMock) as mock:
            mock.return_value = _ticket_ns()
            response = staff_client.put(
                "/api/tickets/1",
                json={},
                headers=TENANT_HEADER
            )
            assert response.status_code == 200

    def test_tenant_create_empty_subdomain_passes_schema(self, admin_client):
        """
        TenantCreate.subdomain requires min_length=1.
        Verify that an empty subdomain yields a 422 validation error.
        """
        response = admin_client.post(
            "/api/tenants/",
            json={"name": "Empty Sub", "subdomain": ""}
        )
        assert response.status_code == 422
