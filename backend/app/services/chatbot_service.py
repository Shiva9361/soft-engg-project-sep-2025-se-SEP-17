from __future__ import annotations

from datetime import datetime
import uuid
from typing import List

from ..repository.chatbot_repository import ChatSessionRepository, ChatMessageRepository
from ..schemas.chatbot_schema import ChatSession, ChatMessage, ChatHistoryResponse
from ..enums.chatbot_enum import MessageSender


class ChatbotService:
    """
    Dummy chatbot orchestration service (no AI calls).
    """
    def __init__(
        self,
        sessionRepository: ChatSessionRepository,
        messageRepository: ChatMessageRepository,
    ) -> None:
        self.sessionRepository = sessionRepository
        self.messageRepository = messageRepository
        self.aiService = None  # Placeholder for future integration

    async def createSession(self, userId: int) -> ChatSession:
        existing = await self.sessionRepository.findActiveByUser(userId)
        if existing:
            return existing
        session = ChatSession(
            sessionId=str(uuid.uuid4()),
            userId=userId,
            startedAt=datetime.utcnow(),
            endedAt=None,
            isActive=True,
        )
        await self.sessionRepository.save(session)
        # Create a greeting message
        await self.messageRepository.save(
            ChatMessage(
                messageId=str(uuid.uuid4()),
                sessionId=session.sessionId,
                sender=MessageSender.SYSTEM,
                content="Welcome to SmartBank virtual assistant. How may I help you today?",
                timestamp=datetime.utcnow(),
                metadata={"source": "SYSTEM"},
            )
        )
        return session

    async def sendMessage(self, sessionId: str, sender: MessageSender, message: str) -> ChatMessage:
        chat_message = ChatMessage(
            messageId=str(uuid.uuid4()),
            sessionId=sessionId,
            sender=sender,
            content=message,
            timestamp=datetime.utcnow(),
            metadata={"length": str(len(message))},
        )
        await self.messageRepository.save(chat_message)

        if sender == MessageSender.USER:
            # Dummy bot response
            bot_response = ChatMessage(
                messageId=str(uuid.uuid4()),
                sessionId=sessionId,
                sender=MessageSender.BOT,
                content="Thanks for your message. A financial advisor will follow up soon.",
                timestamp=datetime.utcnow(),
                metadata={"source": "dummy-response"},
            )
            await self.messageRepository.save(bot_response)
            return bot_response

        return chat_message

    async def endSession(self, sessionId: str) -> ChatSession:
        session = await self.sessionRepository.findById(sessionId)
        if not session:
            raise ValueError("Session not found")
        session.isActive = False
        session.endedAt = datetime.utcnow()
        await self.sessionRepository.save(session)
        return session

    async def getChatHistory(self, sessionId: str) -> ChatHistoryResponse:
        messages = await self.messageRepository.findBySession(sessionId)
        sorted_messages = sorted(messages, key=lambda m: m.timestamp)
        return ChatHistoryResponse(messages=sorted_messages, total=len(sorted_messages))