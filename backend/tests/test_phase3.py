import pytest
from unittest.mock import AsyncMock, patch, MagicMock, ANY
from fastapi.testclient import TestClient
from main import app
from Utils import dependencies as deps
from schemas.admissions import LeadResponse, TicketResponse
from services.chat_service import ChatService

# Dynamic dependency overrides for testing
async def override_current_tenant():
    return {"id": 1, "name": "Stanford University", "subdomain": "stanford", "is_active": True}

async def override_current_superuser():
    return {"id": 1, "email": "admin@stanford.edu", "full_name": "Stanford Admin", "is_active": True, "tenant_id": 1, "is_superuser": True}

client = TestClient(app)

# ----------------- PHASE 3 SYSTEM TESTS -----------------

@pytest.mark.asyncio
@patch("database.chat_repository.create_chat_session")
@patch("database.chat_repository.get_chat_session")
@patch("database.chat_repository.create_chat_message")
@patch("database.chat_repository.get_recent_messages")
@patch("database.chat_repository.update_chat_session_lead_state")
@patch("database.admissions_repository.create_lead", new_callable=AsyncMock)
async def test_lead_capture_conversational_flow(
    mock_create_lead, mock_update_state, mock_recent, mock_msg, mock_session_get, mock_session_create
):
    """Test multi-turn student lead details collection flow and automatic lead scoring/creation."""
    db_mock = MagicMock()
    mock_session_create.return_value = {"id": "session-123", "tenant_id": 1, "lead_state": None}
    mock_session_get.return_value = {"id": "session-123", "tenant_id": 1, "lead_state": None}
    
    # 1. Trigger the Yes confirmation on the Admissions Pitch
    mock_recent.return_value = [
        {"role": "user", "message": "tell me about admissions"},
        {"role": "model", "message": "Here is application info. Would you like our admissions team to contact you?", "intent": "admissions"}
    ]

    res1 = await ChatService.chat_with_bot(
        db=db_mock, tenant_id=1, user_id=None, session_id="session-123", message="yes"
    )
    assert res1["answer"] == "Great! Please enter your full name:"
    mock_update_state.assert_called_with(db_mock, "session-123", {
        "type": "lead", "status": "collecting", "collecting": "name", "trigger_intent": "admissions"
    })

    # 2. Submit name input -> advance state to email
    mock_session_get.return_value = {
        "id": "session-123", "tenant_id": 1, 
        "lead_state": '{"type": "lead", "status": "collecting", "collecting": "name", "trigger_intent": "admissions"}'
    }
    
    res2 = await ChatService.chat_with_bot(
        db=db_mock, tenant_id=1, user_id=None, session_id="session-123", message="John Doe"
    )
    assert res2["answer"] == "Thank you. Please enter your email address:"
    mock_update_state.assert_called_with(db_mock, "session-123", {
        "type": "lead", "status": "collecting", "collecting": "email", "trigger_intent": "admissions", "name": "John Doe"
    })

    # 3. Submit email input -> advance state to phone
    mock_session_get.return_value = {
        "id": "session-123", "tenant_id": 1, 
        "lead_state": '{"type": "lead", "status": "collecting", "collecting": "email", "trigger_intent": "admissions", "name": "John Doe"}'
    }

    res3 = await ChatService.chat_with_bot(
        db=db_mock, tenant_id=1, user_id=None, session_id="session-123", message="john@example.com"
    )
    assert res3["answer"] == "Thank you. Please enter your mobile/phone number:"
    mock_update_state.assert_called_with(db_mock, "session-123", {
        "type": "lead", "status": "collecting", "collecting": "phone", "trigger_intent": "admissions", "name": "John Doe", "email": "john@example.com"
    })

    # 4. Submit phone input -> advance state to course
    mock_session_get.return_value = {
        "id": "session-123", "tenant_id": 1, 
        "lead_state": '{"type": "lead", "status": "collecting", "collecting": "phone", "trigger_intent": "admissions", "name": "John Doe", "email": "john@example.com"}'
    }

    res4 = await ChatService.chat_with_bot(
        db=db_mock, tenant_id=1, user_id=None, session_id="session-123", message="1234567890"
    )
    assert res4["answer"] == "Thank you. What course or program are you interested in?"
    mock_update_state.assert_called_with(db_mock, "session-123", {
        "type": "lead", "status": "collecting", "collecting": "course", "trigger_intent": "admissions", "name": "John Doe", "email": "john@example.com", "phone": "1234567890"
    })

    # 5. Submit course input -> create lead, send mock notification, reset state
    mock_session_get.return_value = {
        "id": "session-123", "tenant_id": 1, 
        "lead_state": '{"type": "lead", "status": "collecting", "collecting": "course", "trigger_intent": "admissions", "name": "John Doe", "email": "john@example.com", "phone": "1234567890"}'
    }

    res5 = await ChatService.chat_with_bot(
        db=db_mock, tenant_id=1, user_id=None, session_id="session-123", message="Computer Science"
    )
    assert "information has been registered" in res5["answer"]
    
    # Assert lead creation is called with HIGH lead score
    mock_create_lead.assert_called_once_with(
        session=db_mock,
        tenant_id=1,
        name="John Doe",
        email="john@example.com",
        mobile="1234567890",
        interested_course="Computer Science",
        lead_score="HIGH",
        lead_status="NEW"
    )
    mock_update_state.assert_called_with(db_mock, "session-123", None)


@pytest.mark.asyncio
@patch("database.chat_repository.create_chat_session")
@patch("database.chat_repository.get_chat_session")
@patch("database.chat_repository.create_chat_message")
@patch("database.chat_repository.update_chat_session_lead_state")
@patch("database.admissions_repository.create_ticket", new_callable=AsyncMock)
@patch("database.observability_repository.log_retrieval", new_callable=AsyncMock)
@patch("database.chat_repository.get_all_messages_for_session", new_callable=AsyncMock)
async def test_direct_human_escalation_trigger(
    mock_get_all, mock_log_retrieval, mock_create_ticket, mock_update_state, mock_msg, mock_session_get, mock_session_create
):
    """Test that direct escalation phrases trigger immediate ticket creation and bypass RAG."""
    db_mock = MagicMock()
    mock_session_get.return_value = {"id": "session-123", "tenant_id": 1, "lead_state": None}
    mock_session_create.return_value = {"id": "session-123", "tenant_id": 1, "lead_state": None}
    mock_create_ticket.return_value = MagicMock(id=999)
    mock_get_all.return_value = []

    res = await ChatService.chat_with_bot(
        db=db_mock, tenant_id=1, user_id=None, session_id="session-123", message="I want to talk to admissions"
    )
    
    assert "Your support request has been created successfully" in res["answer"]
    assert "Ticket ID: TKT-999" in res["answer"]
    assert res["intent"] == "HUMAN_ESCALATION"
    assert res["sources"] == []


@pytest.mark.asyncio
@patch("database.admissions_repository.create_ticket", new_callable=AsyncMock)
def test_create_ticket_api_endpoint(mock_create_ticket):
    """Test POST /tickets route parses payload and forwards it to database repository."""
    mock_create_ticket.return_value = MagicMock(
        id=202,
        tenant_id=1,
        student_name="Jane Smith",
        email="jane@example.com",
        phone="0987654321",
        issue_category="Hostel",
        issue_summary="Room change request",
        status="OPEN",
        assigned_to=None,
        chat_transcript=None,
        created_at=None
    )

    app.dependency_overrides[deps.get_current_tenant] = override_current_tenant

    payload = {
        "student_name": "Jane Smith",
        "email": "jane@example.com",
        "phone": "0987654321",
        "issue_category": "Hostel",
        "issue_summary": "Room change request"
    }

    response = client.post("/api/tickets", json=payload, headers={"X-Tenant": "stanford"})
    assert response.status_code == 201
    assert response.json()["student_name"] == "Jane Smith"
    assert response.json()["status"] == "OPEN"
    mock_create_ticket.assert_called_once_with(
        session=ANY,
        tenant_id=1,
        student_name="Jane Smith",
        email="jane@example.com",
        phone="0987654321",
        issue_category="Hostel",
        issue_summary="Room change request"
    )


@pytest.mark.asyncio
@patch("database.admissions_repository.get_conversion_funnel", new_callable=AsyncMock)
@patch("database.admissions_repository.get_pending_followups", new_callable=AsyncMock)
def test_conversion_and_followup_dashboard_apis(mock_followups, mock_funnel):
    """Test that Conversion Funnel and Follow-up API calls return correctly isolated tenant metrics."""
    mock_funnel.return_value = {
        "funnel": {"visitors": 100, "leads": 20, "contacted": 15, "application_started": 5, "application_submitted": 2, "enrolled": 1},
        "metrics": {"total_leads": 20, "conversion_rate": 5.0, "application_rate": 25.0, "enrollment_rate": 5.0}
    }
    mock_followups.return_value = [
        {"id": 1, "name": "Stale Lead", "email": "stale@example.com", "created_at": None}
    ]

    app.dependency_overrides[deps.get_current_tenant] = override_current_tenant
    app.dependency_overrides[deps.get_current_superuser] = override_current_superuser
    app.dependency_overrides[deps.get_current_active_user] = override_current_superuser

    headers = {"X-Tenant": "stanford"}

    # Funnel API
    response = client.get("/api/conversion-funnel", headers=headers)
    assert response.status_code == 200
    assert response.json()["metrics"]["conversion_rate"] == 5.0

    # Followups API
    response2 = client.get("/api/followups", headers=headers)
    assert response2.status_code == 200
    assert response2.json()[0]["name"] == "Stale Lead"


@pytest.mark.asyncio
@patch("database.chat_repository.create_chat_session")
@patch("database.chat_repository.get_chat_session")
@patch("database.chat_repository.create_chat_message")
@patch("database.chat_repository.update_chat_session_lead_state")
@patch("database.admissions_repository.get_lead_by_email", new_callable=AsyncMock)
@patch("database.admissions_repository.create_lead", new_callable=AsyncMock)
@patch("database.admissions_repository.update_lead", new_callable=AsyncMock)
@patch("database.admissions_repository.create_lead_audit_log", new_callable=AsyncMock)
@patch("database.observability_repository.log_retrieval", new_callable=AsyncMock)
async def test_automatic_lead_capture_scenarios(
    mock_log_retrieval, mock_audit, mock_update_lead, mock_create_lead, mock_get_lead,
    mock_update_state, mock_create_msg, mock_get_session, mock_create_session
):
    db_mock = MagicMock()
    mock_create_session.return_value = {"id": "session-999", "tenant_id": 1, "lead_state": None}
    mock_get_session.return_value = {"id": "session-999", "tenant_id": 1, "lead_state": None}
    
    # --- TEST 1 ---
    # User provides Email and Phone. Expect lead created with HIGH score and NEW status.
    mock_get_lead.return_value = None
    mock_create_lead.return_value = MagicMock(id=55)
    
    res1 = await ChatService.chat_with_bot(
        db=db_mock, tenant_id=1, user_id=None, session_id="session-999",
        message="I want admissions to contact me. Email: akash@gmail.com Phone: 9876543210"
    )
    
    assert "registered successfully" in res1["answer"]
    mock_create_lead.assert_called_once_with(
        session=db_mock,
        tenant_id=1,
        name="Akash",
        email="akash@gmail.com",
        mobile="9876543210",
        interested_course=None,
        city=None,
        lead_score="HIGH",
        lead_status="NEW"
    )
    mock_audit.assert_called_once_with(db_mock, 1, 55, "session-999")
    
    # Reset mocks
    mock_create_lead.reset_mock()
    mock_audit.reset_mock()
    
    # --- TEST 2 ---
    # User provides Email only. Expect lead created with MEDIUM score and PENDING_CONTACT_DETAILS status.
    mock_get_lead.return_value = None
    mock_create_lead.return_value = MagicMock(id=56)
    
    res2 = await ChatService.chat_with_bot(
        db=db_mock, tenant_id=1, user_id=None, session_id="session-999",
        message="I'm interested in joining. My email is akash@gmail.com"
    )
    
    assert "registered successfully" in res2["answer"]
    mock_create_lead.assert_called_once_with(
        session=db_mock,
        tenant_id=1,
        name="Akash",
        email="akash@gmail.com",
        mobile=None,
        interested_course=None,
        city=None,
        lead_score="MEDIUM",
        lead_status="PENDING_CONTACT_DETAILS"
    )
    mock_audit.assert_called_once_with(db_mock, 1, 56, "session-999")

    # Reset mocks
    mock_create_lead.reset_mock()
    mock_audit.reset_mock()
    
    # --- TEST 3 ---
    # User provides Phone only. Expect bot to request missing email, and NOT create lead yet.
    res3 = await ChatService.chat_with_bot(
        db=db_mock, tenant_id=1, user_id=None, session_id="session-999",
        message="Please contact me. Phone: 9876543210"
    )
    
    assert "provide your email address" in res3["answer"]
    mock_create_lead.assert_not_called()
    mock_update_lead.assert_not_called()
    mock_audit.assert_not_called()
    
    # Reset mocks
    mock_create_lead.reset_mock()
    mock_update_lead.reset_mock()
    mock_audit.reset_mock()

    # --- TEST 4 ---
    # Duplicate Submission. Email exists. Expect lead to be updated and no duplicate created.
    existing_lead_mock = MagicMock(id=55, email="akash@gmail.com")
    mock_get_lead.return_value = existing_lead_mock
    mock_update_lead.return_value = existing_lead_mock
    
    res4 = await ChatService.chat_with_bot(
        db=db_mock, tenant_id=1, user_id=None, session_id="session-999",
        message="I want admissions to contact me. Email: akash@gmail.com Phone: 9876543210"
    )
    
    assert "registered successfully" in res4["answer"]
    mock_create_lead.assert_not_called()
    mock_update_lead.assert_called_once_with(
        session=db_mock,
        lead=existing_lead_mock,
        name="Akash",
        mobile="9876543210",
        interested_course=None,
        city=None,
        lead_score="HIGH",
        lead_status="NEW"
    )
    mock_audit.assert_called_once_with(db_mock, 1, 55, "session-999")


@pytest.mark.asyncio
@patch("database.chat_repository.create_chat_session")
@patch("database.chat_repository.get_chat_session")
@patch("database.chat_repository.create_chat_message")
@patch("database.chat_repository.update_chat_session_lead_state")
@patch("database.admissions_repository.get_lead_by_email", new_callable=AsyncMock)
@patch("database.admissions_repository.create_ticket", new_callable=AsyncMock)
@patch("database.observability_repository.log_retrieval", new_callable=AsyncMock)
async def test_human_escalation_ticket_creation(
    mock_log_retrieval, mock_create_ticket, mock_get_lead,
    mock_update_state, mock_create_msg, mock_get_session, mock_create_session
):
    db_mock = MagicMock()
    mock_create_session.return_value = {"id": "session-888", "tenant_id": 1, "lead_state": None}
    mock_get_session.return_value = {"id": "session-888", "tenant_id": 1, "lead_state": None}
    
    # Setup mock lead lookup so we can test contact reuse
    lead_mock = MagicMock()
    lead_mock.name = "Akash"
    lead_mock.email = "akash@gmail.com"
    lead_mock.mobile = "9876543210"
    mock_get_lead.return_value = lead_mock
    
    mock_create_ticket.return_value = MagicMock(id=12345)
    
    # We simulate history messages containing the user's email
    with patch("database.chat_repository.get_all_messages_for_session", new_callable=AsyncMock) as mock_get_all:
        mock_get_all.return_value = [
            {"role": "user", "message": "My email is akash@gmail.com", "intent": "admissions", "created_at": None}
        ]
        
        res = await ChatService.chat_with_bot(
            db=db_mock, tenant_id=1, user_id=None, session_id="session-888",
            message="I would like to speak with someone from the admissions team regarding my application. Please create a support request."
        )
        
        assert "created successfully" in res["answer"]
        assert "Ticket ID: TKT-12345" in res["answer"]
        assert "Category: Admissions" in res["answer"]
        assert "Status: OPEN" in res["answer"]
        
        # Verify RAG was not called (sources should be empty)
        assert res["sources"] == []
        assert res["intent"] == "HUMAN_ESCALATION"
        
        mock_create_ticket.assert_called_once_with(
            session=db_mock,
            tenant_id=1,
            student_name="Akash",
            email="akash@gmail.com",
            phone="9876543210",
            issue_category="Admissions",
            issue_summary="I would like to speak with someone from the admissions team regarding my application. Please create a support request.",
            chat_transcript=ANY,
            status="OPEN"
        )


@pytest.mark.asyncio
@patch("database.admissions_repository.update_ticket", new_callable=AsyncMock)
def test_update_ticket_api_endpoint(mock_update_ticket):
    mock_update_ticket.return_value = MagicMock(
        id=202,
        tenant_id=1,
        status="RESOLVED",
        assigned_to=None,
        student_name="Jane Smith",
        email="jane@example.com",
        phone="0987654321",
        issue_category="Hostel",
        issue_summary="Room change request",
        chat_transcript=None,
        created_at=None
    )
    app.dependency_overrides[deps.get_current_tenant] = override_current_tenant
    app.dependency_overrides[deps.get_current_superuser] = override_current_superuser
    app.dependency_overrides[deps.get_current_active_user] = override_current_superuser

    payload = {"status": "RESOLVED"}
    response = client.put("/api/tickets/202", json=payload, headers={"X-Tenant": "stanford"})
    assert response.status_code == 200
    assert response.json()["status"] == "RESOLVED"
    mock_update_ticket.assert_called_once_with(
        session=ANY,
        tenant_id=1,
        ticket_id=202,
        status="RESOLVED",
        assigned_to=None
    )


@pytest.mark.asyncio
@patch("database.admissions_repository.update_lead_status", new_callable=AsyncMock)
def test_update_lead_api_endpoint(mock_update_lead):
    mock_lead = MagicMock(
        id=101,
        tenant_id=1,
        email="akash@gmail.com",
        mobile="9876543210",
        interested_course="Computer Science",
        city=None,
        source="chatbot",
        lead_status="CONTACTED",
        lead_score="HIGH",
        created_at=None
    )
    mock_lead.name = "Akash"
    mock_update_lead.return_value = mock_lead
    app.dependency_overrides[deps.get_current_tenant] = override_current_tenant
    app.dependency_overrides[deps.get_current_superuser] = override_current_superuser
    app.dependency_overrides[deps.get_current_active_user] = override_current_superuser

    payload = {"lead_status": "CONTACTED"}
    response = client.put("/api/leads/101", json=payload, headers={"X-Tenant": "stanford"})
    assert response.status_code == 200
    assert response.json()["lead_status"] == "CONTACTED"
    mock_update_lead.assert_called_once_with(
        session=ANY,
        tenant_id=1,
        lead_id=101,
        lead_status="CONTACTED",
        lead_score=None
    )



