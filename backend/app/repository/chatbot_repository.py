from __future__ import annotations

from datetime import datetime, timedelta
from typing import List, Optional
import itertools

from ..schemas.chatbot_schema import ChatSession, ChatMessage
from ..enums.chatbot_enum import MessageSender


class ChatSessionRepository:
    """In-memory mock repository for chat sessions."""
    def __init__(self) -> None:
        self._storage: List[ChatSession] = []
        self._seed_demo_data()

    def _seed_demo_data(self) -> None:
        if self._storage:
            return
        now = datetime.utcnow()
        sample_sessions = [
            ("SESSION-001", 1, now - timedelta(minutes=30), None, True),
            ("SESSION-002", 1, now - timedelta(days=1), now - timedelta(days=1, minutes=-15), False),
            ("SESSION-003", 2, now - timedelta(hours=2), now - timedelta(hours=1, minutes=45), False),
        ]
        for session_id, user_id, start, end, active in sample_sessions:
            self._storage.append(
                ChatSession(
                    sessionId=session_id,
                    userId=user_id,
                    startedAt=start,
                    endedAt=end,
                    isActive=active,
                )
            )

    async def save(self, session: ChatSession) -> ChatSession:
        # Upsert by sessionId
        for idx, existing in enumerate(self._storage):
            if existing.sessionId == session.sessionId:
                self._storage[idx] = session
                return session
        self._storage.append(session)
        return session

    async def findById(self, sessionId: str) -> Optional[ChatSession]:
        return next((s for s in self._storage if s.sessionId == sessionId), None)

    async def findActiveByUser(self, userId: int) -> Optional[ChatSession]:
        return next((s for s in self._storage if s.userId == userId and s.isActive), None)


class ChatMessageRepository:
    """In-memory mock repository for chat messages."""
    def __init__(self) -> None:
        self._storage: List[ChatMessage] = []
        self._id_counter = itertools.count(1)
        self._seed_demo_data()

    def _seed_demo_data(self) -> None:
        if self._storage:
            return
        now = datetime.utcnow()
        messages = [
            ("SESSION-001", MessageSender.SYSTEM, "Welcome to SmartBank assistant!"),
            ("SESSION-001", MessageSender.USER, "What is my account balance?"),
            ("SESSION-001", MessageSender.BOT, "Your current balance is ₹42,150."),
            ("SESSION-002", MessageSender.USER, "Show recent transactions."),
            ("SESSION-002", MessageSender.BOT, "Here are your last 5 transactions..."),
            ("SESSION-003", MessageSender.USER, "How can I increase my savings?"),
            ("SESSION-003", MessageSender.BOT, "Try setting up a recurring deposit of ₹5,000."),
        ]
        total_messages = len(messages)
        for i, (session_id, sender, content) in enumerate(messages):
            # Timestamps should be in the past but sequential.
            # We subtract (total - i) minutes.
            # i=0: now - 7 min
            # i=1: now - 6 min
            # ...
            # i=6: now - 1 min
            self._storage.append(
                ChatMessage(
                    messageId=f"MSG-{next(self._id_counter):04d}",
                    sessionId=session_id,
                    sender=sender,
                    content=content,
                    timestamp=now - timedelta(minutes=(total_messages - i)),
                    metadata={"source": sender.value},
                )
            )

    async def save(self, message: ChatMessage) -> ChatMessage:
        self._storage.append(message)
        return message

    async def findBySession(self, sessionId: str) -> List[ChatMessage]:
        return [m for m in self._storage if m.sessionId == sessionId]