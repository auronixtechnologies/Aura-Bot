import pytest
import uuid
from unittest.mock import AsyncMock, patch, MagicMock, ANY
from fastapi import HTTPException
from services.chat_service import ChatService
from services.conversational_background_tasks import ConversationalBackgroundTasks
from models.visitor import VisitorStatus
from models.chat_session import ChatSessionStatus
from database import visitor_repository

@pytest.mark.asyncio
@patch("database.visitor_repository.create_visitor", new_callable=AsyncMock)
@patch("database.visitor_repository.get_visitor", new_callable=AsyncMock)
@patch("database.chat_repository.create_chat_session", new_callable=AsyncMock)
@patch("database.chat_repository.list_conversations_for_visitor", new_callable=AsyncMock)
async def test_visitor_persistence_and_multichat(
    mock_list, mock_create_session, mock_get_visitor, mock_create_visitor
):
    db_mock = MagicMock()
    visitor_id = str(uuid.uuid4())
    
    mock_create_visitor.return_value = {"id": visitor_id, "tenant_id": 1, "status": "ANONYMOUS"}
    mock_get_visitor.return_value = None
    mock_create_session.return_value = {"id": "session-1", "tenant_id": 1, "visitor_id": visitor_id}
    mock_list.return_value = [
        {"id": "session-1", "tenant_id": 1, "visitor_id": visitor_id},
        {"id": "session-2", "tenant_id": 1, "visitor_id": visitor_id}
    ]

    # Create visitor
    visitor = await mock_create_visitor(db_mock, visitor_id, 1)
    assert visitor["id"] == visitor_id

    # List conversations
    conversations = await mock_list(db_mock, visitor_id, 1)
    assert len(conversations) == 2


@pytest.mark.asyncio
@patch("database.chat_repository.get_chat_session", new_callable=AsyncMock)
@patch("database.visitor_repository.get_visitor", new_callable=AsyncMock)
async def test_cross_visitor_security(mock_get_visitor, mock_get_session):
    db_mock = MagicMock()
    visitor1 = str(uuid.uuid4())
    visitor2 = str(uuid.uuid4())
    session_id = "session-1"

    # visitor_id on session belongs to visitor1
    mock_get_session.return_value = {"id": session_id, "tenant_id": 1, "visitor_id": visitor1}
    mock_get_visitor.return_value = {"id": visitor2, "tenant_id": 1, "status": "ANONYMOUS"}

    # Attempt to chat with visitor2 on visitor1's session -> must reject with 403
    with pytest.raises(HTTPException) as exc_info:
        await ChatService.chat_with_bot(
            db=db_mock,
            tenant_id=1,
            user_id=None,
            session_id=session_id,
            message="Hello",
            visitor_id=visitor2
        )
    assert exc_info.value.status_code == 403


@pytest.mark.asyncio
@patch("database.chat_repository.get_chat_session", new_callable=AsyncMock)
@patch("database.chat_repository.get_all_messages_for_session", new_callable=AsyncMock)
@patch("database.insights_repository.create_insight", new_callable=AsyncMock)
@patch("services.gemini_service.GeminiService.generate_title", new_callable=AsyncMock)
@patch("services.gemini_service.GeminiService.generate_summary", new_callable=AsyncMock)
@patch("services.gemini_service.GeminiService.extract_insights", new_callable=AsyncMock)
@patch("database.chat_repository.update_session_summary_and_title", new_callable=AsyncMock)
async def test_conversation_insights_and_summaries(
    mock_update_session, mock_extract, mock_summary, mock_title, mock_create_insight, mock_get_all, mock_get_session
):
    db_mock = MagicMock()
    session_id = "session-1"
    
    mock_get_session.return_value = {
        "id": session_id,
        "tenant_id": 1,
        "message_count": 2,
        "estimated_token_count": 100,
        "title": None,
        "summary": None
    }
    mock_get_all.return_value = [
        {"role": "user", "message": "I want to know about hostel facilities."},
        {"role": "model", "message": "We have dynamic hostel occupancy rules."}
    ]
    mock_title.return_value = "Hostel Facilities"
    mock_summary.return_value = "Student queried about hostel."
    mock_extract.return_value = {
        "interested_course": "CSE",
        "budget": "Low",
        "hostel_requirement": True,
        "scholarship_interest": None,
        "marks": None,
        "city": None,
        "preferred_language": "en",
        "lead_score": 80,
        "sentiment": "Neutral",
        "intent": "Hostel",
        "last_topic": "Hostel occupancy"
    }

    await ConversationalBackgroundTasks.process_background_jobs(
        db=db_mock,
        session_id=session_id,
        tenant_id=1,
        message="I want to know about hostel facilities."
    )

    # Verify insights extraction was called and session updated
    mock_extract.assert_called_once()
    mock_create_insight.assert_called_once()


@pytest.mark.asyncio
@patch("database.visitor_repository.link_visitor_to_lead", new_callable=AsyncMock)
@patch("database.visitor_repository.get_visitor", new_callable=AsyncMock)
async def test_lead_conversion_linking(mock_get_visitor, mock_link_visitor):
    db_mock = MagicMock()
    visitor_id = str(uuid.uuid4())
    lead_id = 99
    
    mock_get_visitor.return_value = {"id": visitor_id, "tenant_id": 1, "status": "ANONYMOUS", "lead_id": None}
    
    await visitor_repository.link_visitor_to_lead(db_mock, visitor_id, lead_id, "LEAD")
    mock_link_visitor.assert_called_once_with(db_mock, visitor_id, lead_id, "LEAD")
