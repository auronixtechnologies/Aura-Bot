import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from fastapi.testclient import TestClient
from main import app
from Utils import dependencies as deps
from schemas.chat import ChatResponse, ChatRequest
from schemas.document import DocumentResponse

# Override dependencies for authentication
async def override_current_tenant():
    return {"id": 1, "name": "Stanford University", "subdomain": "stanford", "is_active": True}

async def override_current_user():
    return {"id": 1, "email": "admin@stanford.edu", "full_name": "Stanford Admin", "is_active": True, "tenant_id": 1, "is_superuser": False}

app.dependency_overrides[deps.get_current_tenant] = override_current_tenant
app.dependency_overrides[deps.get_current_active_user] = override_current_user

client = TestClient(app)

# ----------------- UNIT TESTS -----------------

def test_text_chunking():
    """Unit test for text chunking algorithm."""
    # Create a string of 1000 words
    words = [f"word{i}" for i in range(1000)]
    text = " ".join(words)
    
    # Run chunking logic matching workers/tasks.py
    chunks = []
    chunk_size = 700
    overlap = 100
    i = 0
    while i < len(words):
        chunk_words = words[i:i + chunk_size]
        chunk_text = " ".join(chunk_words)
        chunks.append(chunk_text)
        if len(words) <= chunk_size:
            break
        i += (chunk_size - overlap)
        
    assert len(chunks) == 2
    # Verify first chunk has 700 words
    assert len(chunks[0].split()) == 700
    # Verify second chunk has overlap + remaining
    assert len(chunks[1].split()) == 400
    
    # Verify overlap words (words 600 to 700)
    overlap_words_chunk1 = chunks[0].split()[600:700]
    overlap_words_chunk2 = chunks[1].split()[0:100]
    assert overlap_words_chunk1 == overlap_words_chunk2

@pytest.mark.asyncio
@patch("services.embedding_service.SentenceTransformer")
async def test_embedding_service(mock_transformer_class):
    """Unit test for EmbeddingService.generate_embedding."""
    from services.embedding_service import EmbeddingService
    import numpy as np

    # Reset model cache
    EmbeddingService._model = None

    # Mock model encode method
    mock_model = MagicMock()
    mock_model.encode.return_value = np.array([0.1] * 384)
    mock_transformer_class.return_value = mock_model

    emb = await EmbeddingService.generate_embedding("hello world")
    assert len(emb) == 384
    assert emb[0] == 0.1
    mock_model.encode.assert_called_once_with("hello world", normalize_embeddings=True)


# ----------------- INTEGRATION TESTS -----------------

@patch("services.document_service.DocumentService.upload_document")
def test_upload_document_endpoint(mock_upload):
    """Integration test for POST /documents/upload."""
    mock_upload.return_value = {
        "id": 1,
        "tenant_id": 1,
        "file_name": "test.pdf",
        "file_type": "pdf",
        "upload_status": "pending",
        "created_at": "2026-05-31T00:00:00"
    }
    
    # Perform upload request
    response = client.post(
        "/api/documents/upload",
        files={"file": ("test.pdf", b"pdf content", "application/pdf")},
        headers={"X-Tenant": "stanford"}
    )
    
    assert response.status_code == 201
    json_data = response.json()
    assert json_data["file_name"] == "test.pdf"
    assert json_data["upload_status"] == "pending"


@patch("services.document_service.DocumentService.list_documents")
def test_list_documents_endpoint(mock_list):
    """Integration test for GET /documents."""
    mock_list.return_value = [
        {
            "id": 1,
            "tenant_id": 1,
            "file_name": "test.pdf",
            "file_type": "pdf",
            "upload_status": "completed",
            "created_at": "2026-05-31T00:00:00"
        }
    ]
    
    response = client.get("/api/documents", headers={"X-Tenant": "stanford"})
    assert response.status_code == 200
    json_data = response.json()
    assert len(json_data) == 1
    assert json_data[0]["file_name"] == "test.pdf"


@patch("services.document_service.DocumentService.delete_document")
def test_delete_document_endpoint(mock_delete):
    """Integration test for DELETE /documents/{id}."""
    mock_delete.return_value = True
    
    response = client.delete("/api/documents/1", headers={"X-Tenant": "stanford"})
    assert response.status_code == 204


@patch("services.chat_service.ChatService.chat_with_bot")
def test_chat_endpoint(mock_chat):
    """Integration test for POST /chat."""
    mock_chat.return_value = {
        "session_id": "test-session-uuid",
        "answer": "This is a response based on Stanford's handbook.",
        "intent": "fees",
        "confidence": "HIGH",
        "sources": [
            {"document": "handbook.pdf", "page": 10}
        ]
    }
    
    payload = {"message": "What is the fee policy?"}
    response = client.post("/api/chat/", json=payload, headers={"X-Tenant": "stanford"})
    
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["session_id"] == "test-session-uuid"
    assert "response based on Stanford" in json_data["answer"]
    assert len(json_data["sources"]) == 1
    assert json_data["sources"][0]["document"] == "handbook.pdf"


@patch("services.chat_service.ChatService.get_history")
def test_chat_history_endpoint(mock_history):
    """Integration test for GET /chat/history."""
    mock_history.return_value = [
        {
            "id": 1,
            "session_id": "test-session-uuid",
            "role": "user",
            "message": "hello",
            "created_at": "2026-05-31T00:00:00"
        },
        {
            "id": 2,
            "session_id": "test-session-uuid",
            "role": "model",
            "message": "hi there",
            "created_at": "2026-05-31T00:00:01"
        }
    ]
    
    response = client.get("/api/chat/history?session_id=test-session-uuid", headers={"X-Tenant": "stanford"})
    assert response.status_code == 200
    json_data = response.json()
    assert len(json_data) == 2
    assert json_data[0]["role"] == "user"
    assert json_data[1]["role"] == "model"
