"""
Test suite for the Chatbot API endpoints.
Tests cover:
- Chat session creation
- Message sending
- Session ending
- Chat history retrieval
- Session ownership validation
- Authentication requirements
"""

import pytest
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock
from fastapi import status, HTTPException

from app.main import app
from app.endpoints.chatbot import get_chatbot_service
from app.endpoints.users import get_current_user
from app.models.user_model import User
from app.enums.user_enum import UserRole
from app.enums.chatbot_enum import MessageSender
from app.services.chatbot_service import ChatbotService
from app.repository.chatbot_repository import ChatSessionRepository


# ---------------------------------------------------------------------------
# Helpers & Fixtures
# ---------------------------------------------------------------------------

def mock_chat_session(session_id: str, user_id: int, is_active: bool = True):
    return {
        "sessionId": session_id,
        "userId": user_id,
        "startedAt": datetime.now(),
        "endedAt": None if is_active else datetime.now(),
        "isActive": is_active
    }


def mock_chat_message(message_id: int, session_id: str, sender: str, content: str):
    return {
        "messageId": str(message_id),
        "sessionId": session_id,
        "sender": sender,
        "content": content,
        "timestamp": datetime.now(),
        "metadata": {}
    }


def mock_chat_history(session_id: str, message_count: int = 3):
    messages = []
    for i in range(message_count):
        sender = MessageSender.USER if i % 2 == 0 else MessageSender.BOT
        messages.append(mock_chat_message(i + 1, session_id, sender.value, f"Message {i + 1}"))
    return {
        "messages": messages,
        "total": message_count
    }


class MockSession:
    def __init__(self, session_id: str, user_id: int, is_active: bool = True):
        self.sessionId = session_id
        self.userId = user_id
        self.startedAt = datetime.now()
        self.endedAt = None if is_active else datetime.now()
        self.isActive = is_active


class MockSessionRepository:
    def __init__(self):
        self.sessions = {}
    
    async def findById(self, session_id: str):
        return self.sessions.get(session_id)
    
    def add_session(self, session_id: str, user_id: int, is_active: bool = True):
        session = MockSession(session_id, user_id, is_active)
        self.sessions[session_id] = session


@pytest.fixture
def mock_chatbot_service():
    svc = MagicMock(spec=ChatbotService)
    svc.createSession = AsyncMock()
    svc.sendMessage = AsyncMock()
    svc.endSession = AsyncMock()
    svc.getChatHistory = AsyncMock()
    svc.sessionRepository = MockSessionRepository()
    return svc


# Mock users
MOCK_CUSTOMER_1 = User(userId=1, email="customer1@test.com", role=UserRole.CUSTOMER, username="customer1", createdAt=datetime.now())
MOCK_CUSTOMER_2 = User(userId=2, email="customer2@test.com", role=UserRole.CUSTOMER, username="customer2", createdAt=datetime.now())


def override_get_current_user(user: User):
    async def _override():
        return user
    return _override


# ---------------------------------------------------------------------------
# Authentication Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_create_session_requires_authentication(client):
    """Test that create session endpoint requires authentication."""
    resp = await client.post("/chatbot/session")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_send_message_requires_authentication(client):
    """Test that send message endpoint requires authentication."""
    resp = await client.post("/chatbot/message", json={
        "sessionId": "session-123",
        "message": "Hello",
        "sender": "USER"
    })
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_end_session_requires_authentication(client):
    """Test that end session endpoint requires authentication."""
    resp = await client.post("/chatbot/session/session-123/end")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_get_history_requires_authentication(client):
    """Test that get history endpoint requires authentication."""
    resp = await client.get("/chatbot/session/session-123/history")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# Session Creation Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_create_session_success(client, mock_chatbot_service):
    """Test successful chat session creation."""
    app.dependency_overrides[get_chatbot_service] = lambda: mock_chatbot_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    mock_chatbot_service.createSession.return_value = mock_chat_session("session-1", 1)
    
    resp = await client.post("/chatbot/session")
    
    assert resp.status_code == status.HTTP_201_CREATED
    data = resp.json()
    assert data["sessionId"] == "session-1"
    assert data["userId"] == 1
    assert data["isActive"] is True
    mock_chatbot_service.createSession.assert_called_once_with(1)
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_create_multiple_sessions(client, mock_chatbot_service):
    """Test creating multiple sessions for same user."""
    app.dependency_overrides[get_chatbot_service] = lambda: mock_chatbot_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    mock_chatbot_service.createSession.side_effect = [
        mock_chat_session("session-1", 1),
        mock_chat_session("session-2", 1)
    ]
    
    resp1 = await client.post("/chatbot/session")
    resp2 = await client.post("/chatbot/session")
    
    assert resp1.status_code == status.HTTP_201_CREATED
    assert resp2.status_code == status.HTTP_201_CREATED
    assert resp1.json()["sessionId"] == "session-1"
    assert resp2.json()["sessionId"] == "session-2"
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Message Sending Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_send_message_success(client, mock_chatbot_service):
    """Test successful message sending."""
    app.dependency_overrides[get_chatbot_service] = lambda: mock_chatbot_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    # Add session to mock repository
    mock_chatbot_service.sessionRepository.add_session("session-1", 1)
    mock_chatbot_service.sendMessage.return_value = mock_chat_message(1, "session-1", "USER", "Hello bot")
    
    resp = await client.post("/chatbot/message", json={
        "sessionId": "session-1",
        "message": "Hello bot",
        "sender": "USER"
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["content"] == "Hello bot"
    assert data["sender"] == "USER"
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_send_message_session_not_found(client, mock_chatbot_service):
    """Test sending message to non-existent session."""
    app.dependency_overrides[get_chatbot_service] = lambda: mock_chatbot_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    resp = await client.post("/chatbot/message", json={
        "sessionId": "nonexistent",
        "message": "Hello",
        "sender": "USER"
    })
    
    assert resp.status_code == status.HTTP_404_NOT_FOUND
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_send_message_wrong_user(client, mock_chatbot_service):
    """Test sending message to another user's session."""
    app.dependency_overrides[get_chatbot_service] = lambda: mock_chatbot_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_2)
    
    # Add session owned by user 1
    mock_chatbot_service.sessionRepository.add_session("session-1", 1)
    
    resp = await client.post("/chatbot/message", json={
        "sessionId": "session-1",
        "message": "Hello",
        "sender": "USER"
    })
    
    assert resp.status_code == status.HTTP_404_NOT_FOUND
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_send_message_service_verification(client, mock_chatbot_service):
    """Test that send message service is called correctly."""
    app.dependency_overrides[get_chatbot_service] = lambda: mock_chatbot_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    mock_chatbot_service.sessionRepository.add_session("session-1", 1)
    mock_chatbot_service.sendMessage.return_value = mock_chat_message(1, "session-1", "USER", "Test")
    
    resp = await client.post("/chatbot/message", json={
        "sessionId": "session-1",
        "message": "Test",
        "sender": "USER"
    })
    
    assert resp.status_code == status.HTTP_200_OK
    mock_chatbot_service.sendMessage.assert_called_once_with("session-1", MessageSender.USER, "Test")
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# End Session Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_end_session_success(client, mock_chatbot_service):
    """Test successful session ending."""
    app.dependency_overrides[get_chatbot_service] = lambda: mock_chatbot_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    mock_chatbot_service.sessionRepository.add_session("session-1", 1)
    mock_chatbot_service.endSession.return_value = mock_chat_session("session-1", 1, is_active=False)
    
    resp = await client.post("/chatbot/session/session-1/end")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["sessionId"] == "session-1"
    assert data["isActive"] is False
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_end_session_not_found(client, mock_chatbot_service):
    """Test ending non-existent session."""
    app.dependency_overrides[get_chatbot_service] = lambda: mock_chatbot_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    resp = await client.post("/chatbot/session/nonexistent/end")
    
    assert resp.status_code == status.HTTP_404_NOT_FOUND
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_end_session_wrong_user(client, mock_chatbot_service):
    """Test ending another user's session."""
    app.dependency_overrides[get_chatbot_service] = lambda: mock_chatbot_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_2)
    
    mock_chatbot_service.sessionRepository.add_session("session-1", 1)
    
    resp = await client.post("/chatbot/session/session-1/end")
    
    assert resp.status_code == status.HTTP_404_NOT_FOUND
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Chat History Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_history_success(client, mock_chatbot_service):
    """Test successful chat history retrieval."""
    app.dependency_overrides[get_chatbot_service] = lambda: mock_chatbot_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    mock_chatbot_service.sessionRepository.add_session("session-1", 1)
    mock_chatbot_service.getChatHistory.return_value = mock_chat_history("session-1", 5)
    
    resp = await client.get("/chatbot/session/session-1/history")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data["messages"]) == 5
    assert data["total"] == 5
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_history_empty(client, mock_chatbot_service):
    """Test chat history when no messages exist."""
    app.dependency_overrides[get_chatbot_service] = lambda: mock_chatbot_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    mock_chatbot_service.sessionRepository.add_session("session-1", 1)
    mock_chatbot_service.getChatHistory.return_value = mock_chat_history("session-1", 0)
    
    resp = await client.get("/chatbot/session/session-1/history")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data["messages"]) == 0
    assert data["total"] == 0
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_history_session_not_found(client, mock_chatbot_service):
    """Test getting history for non-existent session."""
    app.dependency_overrides[get_chatbot_service] = lambda: mock_chatbot_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    resp = await client.get("/chatbot/session/nonexistent/history")
    
    assert resp.status_code == status.HTTP_404_NOT_FOUND
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_history_wrong_user(client, mock_chatbot_service):
    """Test getting history for another user's session."""
    app.dependency_overrides[get_chatbot_service] = lambda: mock_chatbot_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_2)
    
    mock_chatbot_service.sessionRepository.add_session("session-1", 1)
    
    resp = await client.get("/chatbot/session/session-1/history")
    
    assert resp.status_code == status.HTTP_404_NOT_FOUND
    
    app.dependency_overrides.clear()
