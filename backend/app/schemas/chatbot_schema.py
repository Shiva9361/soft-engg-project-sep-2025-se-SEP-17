from datetime import datetime
from typing import List, Dict
from pydantic import BaseModel, Field

from ..enums.chatbot_enum import MessageSender


class ChatMessage(BaseModel):
    messageId: str
    sessionId: str
    sender: MessageSender
    content: str
    timestamp: datetime
    metadata: Dict[str, str | int] = {}


class ChatSession(BaseModel):
    sessionId: str
    userId: int
    startedAt: datetime
    endedAt: datetime | None = None
    isActive: bool = True


class ChatHistoryResponse(BaseModel):
    messages: List[ChatMessage]
    total: int = Field(..., ge=0)
