from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Dict, List
import random
import os
import json
import uuid
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field

from ..repository.financial_repository import TransactionRepository, FinancialTipRepository
from ..schemas.financial_schema import (
    PersonalizedTipsResponse,
    SpendingAnalysis,
    SavingSuggestionsResponse,
    InvestmentRecommendationsResponse,
    FinancialTip,
)
from ..enums.financial_enum import TransactionType, TipCategory
from ..config import settings


class FinancialAdvisoryService:
    """
    Provides financial advisory insights using LangChain and Groq.
    """

    def __init__(
        self,
        transactionRepository: TransactionRepository,
        tipRepository: FinancialTipRepository,
    ) -> None:
        self.transactionRepository = transactionRepository
        self.tipRepository = tipRepository
        self.langchain_chat = ChatGroq(
            temperature=0, groq_api_key=settings.GROQ_API_KEY, model_name="llama-3.1-8b-instant")

    async def generatePersonalizedTips(self, userId: int) -> PersonalizedTipsResponse:
        parser = JsonOutputParser(pydantic_object=PersonalizedTipsResponse)
        prompt = ChatPromptTemplate.from_messages([
            ("system",
             "You are a helpful assistant that provides personalized financial tips in JSON format. Ensure each tip includes tipId (UUID), userId (int), category (enum: SAVING, INVESTMENT, EXPENSE_MANAGEMENT, DEBT_REDUCTION, TAX_PLANNING), title (str), content (str), priority (int), generatedAt (datetime in ISO format), and isRead (bool)."),
            ("user",
             "Generate 5 personalized financial tips for user {userId}.\n{format_instructions}"),
        ])
        chain = prompt | self.langchain_chat | parser

        try:
            tips_data = await chain.ainvoke({
                "userId": userId,
                "format_instructions": parser.get_format_instructions(),
            })
            # Ensure each tip is a FinancialTip object
            financial_tips = [FinancialTip(**tip) for tip in tips_data['tips']]
            return PersonalizedTipsResponse(tips=financial_tips, total=len(financial_tips))
        except Exception as e:
            # Fallback to dummy data if AI fails
            current_time = datetime.utcnow()
            return PersonalizedTipsResponse(
                tips=[
                    FinancialTip(
                        tipId=str(uuid.uuid4()),
                        userId=userId,
                        category=TipCategory.EXPENSE_MANAGEMENT,
                        title="Create a Budget",
                        content="Track your income and expenses to understand where your money goes.",
                        priority=1,
                        generatedAt=current_time,
                        isRead=False
                    ),
                    FinancialTip(
                        tipId=str(uuid.uuid4()),
                        userId=userId,
                        category=TipCategory.SAVING,
                        title="Automate Savings",
                        content="Set up automatic transfers to your savings account each payday.",
                        priority=1,
                        generatedAt=current_time,
                        isRead=False
                    ),
                    FinancialTip(
                        tipId=str(uuid.uuid4()),
                        userId=userId,
                        category=TipCategory.DEBT_REDUCTION,
                        title="Pay Off High-Interest Debt",
                        content="Focus on paying down credit cards or other high-interest loans first.",
                        priority=2,
                        generatedAt=current_time,
                        isRead=False
                    ),
                    FinancialTip(
                        tipId=str(uuid.uuid4()),
                        userId=userId,
                        category=TipCategory.INVESTMENT,
                        title="Build an Emergency Fund",
                        content="Aim for 3-6 months of living expenses in an easily accessible savings account.",
                        priority=1,
                        generatedAt=current_time,
                        isRead=False
                    ),
                    FinancialTip(
                        tipId=str(uuid.uuid4()),
                        userId=userId,
                        category=TipCategory.EXPENSE_MANAGEMENT,
                        title="Review Subscriptions",
                        content="Cancel any unused subscriptions to save money monthly.",
                        priority=3,
                        generatedAt=current_time,
                        isRead=False
                    ),
                ],
                total=5
            )

    async def analyzeSpendingPattern(self, userId: int, start: datetime, end: datetime) -> SpendingAnalysis:
        transactions = await self.transactionRepository.findByUserId(userId, start, end)

        if not transactions:
            return SpendingAnalysis(
                totalSpent=Decimal("0"),
                categoryBreakdown={},
                trends=[],
                anomalies=[],
            )

        transaction_list = "\n".join(
            [f"- {tx.timestamp.date()}: ₹{tx.amount} in {tx.category} ({tx.type})" for tx in transactions]
        )

        parser = JsonOutputParser(pydantic_object=SpendingAnalysis)
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful assistant that analyzes spending patterns and provides insights in JSON format."),
            ("user",
             "Analyze the following transactions for user {userId} from {start_date} to {end_date}:\n{transactions}\n\n{format_instructions}"),
        ])
        chain = prompt | self.langchain_chat | parser

        try:
            analysis = await chain.ainvoke({
                "userId": userId,
                "start_date": start.date(),
                "end_date": end.date(),
                "transactions": transaction_list,
                "format_instructions": parser.get_format_instructions(),
            })
            return SpendingAnalysis(
                totalSpent=analysis['totalSpent'],
                categoryBreakdown=analysis['categoryBreakdown'],
                trends=analysis['trends'],
                anomalies=analysis['anomalies'],
            )
        except Exception as e:
            print(e)
            return await self.fallback_analyzeSpendingPattern(transactions)

    async def fallback_analyzeSpendingPattern(self, transactions: List) -> SpendingAnalysis:
        total_spent = Decimal("0")
        breakdown: Dict[str, Decimal] = {}

        for tx in transactions:
            if tx.type == TransactionType.DEBIT:
                total_spent += tx.amount
            breakdown[tx.category] = breakdown.get(
                tx.category, Decimal("0")) + tx.amount

        trends: List[str] = []
        if total_spent > Decimal("1000"):
            trends.append("Higher spending than a typical month.")
        if "Savings Transfer" in breakdown:
            trends.append("You consistently transfer money to savings.")

        anomalies = [
            f"High expense in {tx.category} on {tx.timestamp.date()} (₹{tx.amount})"
            for tx in transactions if tx.amount > Decimal("200")
        ]

        return SpendingAnalysis(
            totalSpent=Decimal(str(round(total_spent, 2))),
            categoryBreakdown={k: Decimal(str(round(v, 2)))
                               for k, v in breakdown.items()},
            trends=trends,
            anomalies=anomalies[:3],
        )

    async def getSavingSuggestions(self, userId: int) -> SavingSuggestionsResponse:
        parser = JsonOutputParser(
            pydantic_object=SavingSuggestionsResponse)
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful assistant that provides saving suggestions in JSON format."),
            ("user",
             "Generate 3 practical saving suggestions for user {userId}.\n{format_instructions}"),
        ])
        chain = prompt | self.langchain_chat | parser

        try:
            suggestions = await chain.ainvoke({
                "userId": userId,
                "format_instructions": parser.get_format_instructions(),
            })
            return SavingSuggestionsResponse(suggestions=suggestions['suggestions'])
        except Exception as e:
            return SavingSuggestionsResponse(
                suggestions=[
                    "Cancel unused subscriptions.",
                    "Cook at home more often.",
                    "Use public transport or carpool.",
                ]
            )

    async def getInvestmentRecommendations(self, userId: int, riskProfile: str) -> InvestmentRecommendationsResponse:
        parser = JsonOutputParser(
            pydantic_object=InvestmentRecommendationsResponse)
        prompt = ChatPromptTemplate.from_messages([
            ("system",
             "You are a helpful assistant that provides investment recommendations in JSON format."),
            ("user",
             "Generate 2 investment recommendations for user {userId} with a {riskProfile} risk profile.\n{format_instructions}"),
        ])
        chain = prompt | self.langchain_chat | parser

        try:
            recommendations = await chain.ainvoke({
                "userId": userId,
                "riskProfile": riskProfile,
                "format_instructions": parser.get_format_instructions(),
            })
            return InvestmentRecommendationsResponse(recommendations=recommendations['recommendations'])
        except Exception as e:
            return InvestmentRecommendationsResponse(
                recommendations=[
                    "Consider investing in a diversified index fund.",
                    "Look into government bonds for lower-risk returns.",
                ]
            )
