from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Dict, List
import random
import os
import json
from groq import Groq
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.pydantic_v1 import BaseModel, Field

from ..repository.financial_repository import TransactionRepository, FinancialTipRepository
from ..schemas.financial_schema import (
    PersonalizedTipsResponse,
    SpendingAnalysis,
    SavingSuggestionsResponse,
    InvestmentRecommendationsResponse,
)
from ..enums.financial_enum import TransactionType


class SpendingAnalysisPydantic(BaseModel):
    totalSpent: Decimal = Field(description="Total amount spent")
    categoryBreakdown: Dict[str, Decimal] = Field(description="Breakdown of spending by category")
    trends: List[str] = Field(description="Spending trends")
    anomalies: List[str] = Field(description="Spending anomalies")


class FinancialAdvisoryService:
    """
    Provides dummy financial advisory insights using seeded data.
    """

    def __init__(
        self,
        transactionRepository: TransactionRepository,
        tipRepository: FinancialTipRepository,
    ) -> None:
        self.transactionRepository = transactionRepository
        self.tipRepository = tipRepository
        self.aiService = Groq(api_key=os.environ.get("GROQ_API_KEY"))
        self.langchain_chat = ChatGroq(temperature=0, groq_api_key=os.environ.get("GROQ_API_KEY"), model_name="mixtral-8x7b-32768")

    async def generatePersonalizedTips(self, userId: int) -> PersonalizedTipsResponse:
        prompt = f"Generate 5 personalized financial tips for a user with ID {userId}. Focus on general financial well-being, saving, and smart spending. Provide each tip as a separate point."
        chat_completion = await self.aiService.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model="mixtral-8x7b-32768",
            temperature=0.7,
            max_tokens=500,
        )

        tips_content = chat_completion.choices[0].message.content
        # Assuming tips are line-separated, or can be split by a common delimiter
        generated_tips = [tip.strip()
                          for tip in tips_content.split('\n') if tip.strip()]

        # For now, we'll just return the generated tips directly.
        # In a real scenario, you might want to store these or combine with existing ones.
        return PersonalizedTipsResponse(tips=generated_tips[:5], total=len(generated_tips))

    async def analyzeSpendingPattern(self, userId: int, start: datetime, end: datetime) -> SpendingAnalysis:
        transactions = await self.transactionRepository.findByUserId(userId, start, end)
        
        if not transactions:
            return SpendingAnalysis(
                totalSpent=Decimal("0"),
                categoryBreakdown={},
                trends=[],
                anomalies=[],
            )

        # Prepare transaction data for the prompt
        transaction_list = "\n".join(
            [f"- {tx.timestamp.date()}: ₹{tx.amount} in {tx.category} ({tx.type})" for tx in transactions]
        )

        parser = JsonOutputParser(pydantic_object=SpendingAnalysisPydantic)

        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful assistant that analyzes spending patterns and provides insights in JSON format."),
            ("user", "Analyze the following transactions for user {userId} from {start_date} to {end_date}:\n{transactions}\n\n{format_instructions}"),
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
            # Fallback to the old logic if the AI fails or returns an unexpected format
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
        prompt = f"Generate 3 practical saving suggestions for a user with ID {userId}. Focus on actionable advice. Provide each suggestion as a separate point."
        chat_completion = await self.aiService.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model="mixtral-8x7b-32768",
            temperature=0.7,
            max_tokens=500,
        )

        suggestions_content = chat_completion.choices[0].message.content
        generated_suggestions = [
            s.strip() for s in suggestions_content.split('\n') if s.strip()]

        return SavingSuggestionsResponse(suggestions=generated_suggestions[:3])

    async def getInvestmentRecommendations(self, userId: int, riskProfile: str) -> InvestmentRecommendationsResponse:
        prompt = f"Generate 2 investment recommendations for a user with ID {userId} who has a {riskProfile} risk profile. Provide actionable advice. Provide each recommendation as a separate point."
        chat_completion = await self.aiService.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model="mixtral-8x7b-32768",
            temperature=0.7,
            max_tokens=500,
        )

        recommendations_content = chat_completion.choices[0].message.content
        generated_recommendations = [
            r.strip() for r in recommendations_content.split('\n') if r.strip()]

        return InvestmentRecommendationsResponse(
            recommendations=generated_recommendations[:2]
        )
