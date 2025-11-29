"""
Tests for chatbot repository (in-memory storage).
"""
import pytest
from datetime import datetime, timedelta
from app.repository.chatbot_repository import ChatSessionRepository, ChatMessageRepository
from app.schemas.chatbot_schema import ChatSession, ChatMessage
from app.enums.chatbot_enum import MessageSender


# Fixtures
@pytest.fixture
def session_repo():
    """Create a fresh ChatSessionRepository for each test."""
    return ChatSessionRepository()


@pytest.fixture
def message_repo():
    """Create a fresh ChatMessageRepository for each test."""
    return ChatMessageRepository()


# ChatSessionRepository Tests

@pytest.mark.asyncio
async def test_session_repo_has_demo_data(session_repo):
    """Test that repository is seeded with demo data."""
    session = await session_repo.findById("SESSION-001")
    assert session is not None
    assert session.userId == 1
    assert session.isActive is True


@pytest.mark.asyncio
async def test_save_new_session(session_repo):
    """Test saving a new chat session."""
    new_session = ChatSession(
        sessionId="SESSION-NEW",
        userId=99,
        startedAt=datetime.utcnow(),
        endedAt=None,
        isActive=True
    )
    
    saved = await session_repo.save(new_session)
    
    assert saved.sessionId == "SESSION-NEW"
    assert saved.userId == 99
    assert saved.isActive is True


@pytest.mark.asyncio
async def test_save_updates_existing_session(session_repo):
    """Test that saving an existing session updates it."""
    # Get existing session
    existing = await session_repo.findById("SESSION-001")
    assert existing.isActive is True
    
    # Update and save
    existing.isActive = False
    existing.endedAt = datetime.utcnow()
    
    updated = await session_repo.save(existing)
    
    assert updated.isActive is False
    assert updated.endedAt is not None
    
    # Verify the update persisted
    retrieved = await session_repo.findById("SESSION-001")
    assert retrieved.isActive is False


@pytest.mark.asyncio
async def test_find_by_id_not_found(session_repo):
    """Test finding a session that doesn't exist."""
    result = await session_repo.findById("NONEXISTENT")
    assert result is None


@pytest.mark.asyncio
async def test_find_active_by_user(session_repo):
    """Test finding active session for a user."""
    active_session = await session_repo.findActiveByUser(1)
    
    assert active_session is not None
    assert active_session.sessionId == "SESSION-001"
    assert active_session.userId == 1
    assert active_session.isActive is True


@pytest.mark.asyncio
async def test_find_active_by_user_no_active(session_repo):
    """Test finding active session when user has no active sessions."""
    # User 2 has no active sessions in demo data
    active_session = await session_repo.findActiveByUser(2)
    assert active_session is None


@pytest.mark.asyncio
async def test_multiple_sessions_per_user(session_repo):
    """Test user can have multiple sessions (only one active)."""
    # Create new active session for user 1
    new_session = ChatSession(
        sessionId="SESSION-NEW-ACTIVE",
        userId=1,
        startedAt=datetime.utcnow(),
        endedAt=None,
        isActive=True
    )
    await session_repo.save(new_session)
    
    # Find active should return the first active one encountered
    active = await session_repo.findActiveByUser(1)
    assert active is not None
    assert active.userId == 1
    assert active.isActive is True


# ChatMessageRepository Tests

@pytest.mark.asyncio
async def test_message_repo_has_demo_data(message_repo):
    """Test that message repository is seeded with demo data."""
    messages = await message_repo.findBySession("SESSION-001")
    assert len(messages) >= 3  # Should have system, user, bot messages


@pytest.mark.asyncio
async def test_save_message(message_repo):
    """Test saving a new message."""
    new_message = ChatMessage(
        messageId="MSG-TEST-001",
        sessionId="SESSION-TEST",
        sender=MessageSender.USER,
        content="Test message content",
        timestamp=datetime.utcnow(),
        metadata={"test": "value", "count": 123}
    )
    
    saved = await message_repo.save(new_message)
    
    assert saved.messageId == "MSG-TEST-001"
    assert saved.sender == MessageSender.USER
    assert saved.content == "Test message content"
    assert saved.metadata["test"] == "value"
    assert saved.metadata["count"] == 123


@pytest.mark.asyncio
async def test_find_by_session(message_repo):
    """Test finding all messages for a session."""
    messages = await message_repo.findBySession("SESSION-001")
    
    assert len(messages) >= 3
    # All messages should belong to the same session
    for msg in messages:
        assert msg.sessionId == "SESSION-001"


@pytest.mark.asyncio
async def test_find_by_session_empty(message_repo):
    """Test finding messages for a session with no messages."""
    messages = await message_repo.findBySession("NONEXISTENT-SESSION")
    assert messages == []


@pytest.mark.asyncio
async def test_message_sender_types(message_repo):
    """Test different message sender types."""
    session_id = "SESSION-SENDER-TEST"
    
    # Save messages from different senders
    senders = [MessageSender.SYSTEM, MessageSender.USER, MessageSender.BOT]
    for sender in senders:
        msg = ChatMessage(
            messageId=f"MSG-{sender.value}",
            sessionId=session_id,
            sender=sender,
            content=f"Message from {sender.value}",
            timestamp=datetime.utcnow()
        )
        await message_repo.save(msg)
    
    # Verify all were saved
    messages = await message_repo.findBySession(session_id)
    assert len(messages) == 3
    
    saved_senders = {msg.sender for msg in messages}
    assert saved_senders == set(senders)


@pytest.mark.asyncio
async def test_message_ordering_preservation(message_repo):
    """Test that messages maintain their order."""
    session_id = "SESSION-ORDER-TEST"
    
    # Save messages with different timestamps
    for i in range(3):
        msg = ChatMessage(
            messageId=f"MSG-ORDER-{i}",
            sessionId=session_id,
            sender=MessageSender.USER,
            content=f"Message {i}",
            timestamp=datetime.utcnow() - timedelta(seconds=10-i)
        )
        await message_repo.save(msg)
    
    messages = await message_repo.findBySession(session_id)
    assert len(messages) == 3
    
    # Messages should be in the order they were saved
    assert messages[0].messageId == "MSG-ORDER-0"
    assert messages[1].messageId == "MSG-ORDER-1"
    assert messages[2].messageId == "MSG-ORDER-2"


@pytest.mark.asyncio
async def test_message_metadata_optional(message_repo):
    """Test that message metadata is optional."""
    msg = ChatMessage(
        messageId="MSG-NO-META",
        sessionId="SESSION-TEST",
        sender=MessageSender.BOT,
        content="Message without metadata",
        timestamp=datetime.utcnow()
    )
    
    saved = await message_repo.save(msg)
    assert saved.messageId == "MSG-NO-META"
