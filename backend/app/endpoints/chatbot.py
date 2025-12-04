from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional

from ..services.chatbot_service import ChatbotService
from ..repository.chatbot_repository import ChatSessionRepository, ChatMessageRepository
from ..schemas.chatbot_schema import ChatSession, ChatMessage, ChatHistoryResponse
from ..enums.chatbot_enum import MessageSender
from .users import get_current_user
from ..models.user_model import User


router = APIRouter(
    prefix="/chatbot",
    tags=["Chatbot"],
    dependencies=[Depends(get_current_user)],
)


class SendMessageRequest(BaseModel):
    sessionId: str
    message: str
    sender: MessageSender = MessageSender.USER


# Global instances for in-memory repositories to ensure they are singletons
session_repository_instance = ChatSessionRepository()
message_repository_instance = ChatMessageRepository()

def get_chatbot_service() -> ChatbotService:
    # Use the global instances for the repositories
    return ChatbotService(session_repository_instance, message_repository_instance)


@router.post("/session", response_model=ChatSession, status_code=status.HTTP_201_CREATED)
async def create_session(
    current_user: User = Depends(get_current_user),
    service: ChatbotService = Depends(get_chatbot_service),
):
    return await service.createSession(current_user.userId)


@router.post("/message", response_model=ChatMessage)
async def send_message(
    payload: SendMessageRequest,
    current_user: User = Depends(get_current_user),
    service: ChatbotService = Depends(get_chatbot_service),
):
    # Ensure session belongs to current user
    session = await service.sessionRepository.findById(payload.sessionId)
    if not session or session.userId != current_user.userId:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    return await service.sendMessage(payload.sessionId, payload.sender, payload.message)


@router.post("/session/{sessionId}/end", response_model=ChatSession)
async def end_session(
    sessionId: str,
    current_user: User = Depends(get_current_user),
    service: ChatbotService = Depends(get_chatbot_service),
):
    session = await service.sessionRepository.findById(sessionId)
    if not session or session.userId != current_user.userId:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    return await service.endSession(sessionId)


@router.get("/session/{sessionId}/history", response_model=ChatHistoryResponse)
async def get_history(
    sessionId: str,
    current_user: User = Depends(get_current_user),
    service: ChatbotService = Depends(get_chatbot_service),
):
    session = await service.sessionRepository.findById(sessionId)
    if not session or session.userId != current_user.userId:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    return await service.getChatHistory(sessionId)