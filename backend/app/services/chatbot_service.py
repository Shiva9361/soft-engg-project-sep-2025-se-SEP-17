from __future__ import annotations

from datetime import datetime
import uuid
from typing import List
import os
from groq import Groq
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field

from ..repository.chatbot_repository import ChatSessionRepository, ChatMessageRepository
from ..repository.account_repository import AccountRepository
from ..schemas.chatbot_schema import ChatSession, ChatMessage, ChatHistoryResponse
from ..enums.chatbot_enum import MessageSender
from ..config import settings


class ChatbotResponsePydantic(BaseModel):
    content: str = Field(description="The content of the bot's response")
    metadata: dict = Field(description="Metadata associated with the response")


class ChatbotService:
    """
    Chatbot orchestration service with LangChain and Groq integration.
    """

    def __init__(
        self,
        sessionRepository: ChatSessionRepository,
        messageRepository: ChatMessageRepository,
        accountRepository: AccountRepository,
    ) -> None:
        self.sessionRepository = sessionRepository
        self.messageRepository = messageRepository
        self.accountRepository = accountRepository
        # self.aiService = Groq(api_key=settings.GROQ_API_KEY)
        self.langchain_chat = ChatGroq(
            temperature=0, groq_api_key=settings.GROQ_API_KEY, model_name="llama-3.1-8b-instant")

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
            # Fetch user context (accounts and balances)
            session = await self.sessionRepository.findById(sessionId)
            if not session:
                 raise ValueError("Session not found")
            
            accounts = await self.accountRepository.findByUser(session.userId)
            account_context = "User Accounts:\n"
            if accounts:
                for acc in accounts:
                    account_context += f"- {acc.accountType} Account ({acc.accountNumber}): ₹{acc.balance}\n"
            else:
                account_context += "No accounts found.\n"

            history = await self.getChatHistory(sessionId)
            history_formatted = "\n".join(
                [f"{msg.sender}: {msg.content}" for msg in history.messages])

            parser = JsonOutputParser(pydantic_object=ChatbotResponsePydantic)

            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are a helpful financial assistant. Provide a response in JSON format. Use the provided user account information to answer questions about balances and accounts. If you do not have some infomration just say that you do not have it and do not hallucinate."),
                ("user",
                 "User Context:\n{account_context}\n\nChat History:\n{history}\n\nUser Message: {message}\n\n{format_instructions}"),
            ])

            chain = prompt | self.langchain_chat | parser

            try:
                response_data = await chain.ainvoke({
                    "account_context": account_context,
                    "history": history_formatted,
                    "message": message,
                    "format_instructions": parser.get_format_instructions(),
                })

                bot_response = ChatMessage(
                    messageId=str(uuid.uuid4()),
                    sessionId=sessionId,
                    sender=MessageSender.BOT,
                    content=response_data['content'],
                    timestamp=datetime.utcnow(),
                    metadata=response_data['metadata'],
                )
                await self.messageRepository.save(bot_response)
                return bot_response
            except Exception as e:
                # Fallback to a simple response if the AI fails
                print(e)
                bot_response = ChatMessage(
                    messageId=str(uuid.uuid4()),
                    sessionId=sessionId,
                    sender=MessageSender.BOT,
                    content="I am having trouble connecting to my brain right now. Please try again later.",
                    timestamp=datetime.utcnow(),
                    metadata={"source": "error-fallback"},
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
