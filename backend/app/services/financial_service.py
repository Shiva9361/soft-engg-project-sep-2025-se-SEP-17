from __future__ import annotations

from datetime import datetime, timedelta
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
    FinancialHealthScoreResponse,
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

    async def _is_new_customer(self, userId: int) -> bool:
        """
        Checks if a customer is considered 'new' based on transaction history.
        A customer is new if they have fewer than 5 transactions.
        """
        # We'll check the last 6 months of data to determine if they are active
        start = datetime.utcnow() - timedelta(days=180)
        end = datetime.utcnow()
        transactions = await self.transactionRepository.findByUserId(userId, start, end)
        return len(transactions) < 5

    async def generatePersonalizedTips(self, userId: int) -> PersonalizedTipsResponse:
        is_new = await self._is_new_customer(userId)
        
        if is_new:
            current_time = datetime.utcnow()
            return PersonalizedTipsResponse(
                tips=[
                    FinancialTip(
                        tipId=str(uuid.uuid4()),
                        userId=userId,
                        category=TipCategory.EXPENSE_MANAGEMENT,
                        title="Welcome! Start Tracking",
                        content="As a new customer, start by tracking your daily expenses to build a financial profile.",
                        priority=1,
                        generatedAt=current_time,
                        isRead=False
                    ),
                    FinancialTip(
                        tipId=str(uuid.uuid4()),
                        userId=userId,
                        category=TipCategory.SAVING,
                        title="Set a Savings Goal",
                        content="Define a simple savings goal, like an emergency fund, to get started.",
                        priority=1,
                        generatedAt=current_time,
                        isRead=False
                    ),
                    FinancialTip(
                        tipId=str(uuid.uuid4()),
                        userId=userId,
                        category=TipCategory.EXPENSE_MANAGEMENT,
                        title="Explore Our App",
                        content="Check out the dashboard to see where your money is going as you transact more.",
                        priority=2,
                        generatedAt=current_time,
                        isRead=False
                    )
                ],
                total=3,
                isNewCustomer=True
            )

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
            return PersonalizedTipsResponse(tips=financial_tips, total=len(financial_tips), isNewCustomer=False)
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
                    # ... (keep other fallback tips if desired, truncated for brevity)
                ],
                total=1,
                isNewCustomer=False
            )

    async def analyzeSpendingPattern(self, userId: int, start: datetime, end: datetime) -> SpendingAnalysis:
        transactions = await self.transactionRepository.findByUserId(userId, start, end)
        is_new = await self._is_new_customer(userId)

        if not transactions or is_new:
            return SpendingAnalysis(
                totalSpent=Decimal("0"),
                categoryBreakdown={},
                trends=["Not enough data to analyze spending trends yet."],
                anomalies=[],
                isNewCustomer=True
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
                isNewCustomer=False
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
            isNewCustomer=False
        )

    async def getSavingSuggestions(self, userId: int) -> SavingSuggestionsResponse:
        is_new = await self._is_new_customer(userId)
        if is_new:
             return SavingSuggestionsResponse(
                suggestions=[
                    "Start by saving a small percentage of your income.",
                    "Open a dedicated savings account.",
                    "Track your daily expenses to identify saving opportunities."
                ],
                isNewCustomer=True
            )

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
            return SavingSuggestionsResponse(suggestions=suggestions['suggestions'], isNewCustomer=False)
        except Exception as e:
            return SavingSuggestionsResponse(
                suggestions=[
                    "Cancel unused subscriptions.",
                    "Cook at home more often.",
                    "Use public transport or carpool.",
                ],
                isNewCustomer=False
            )

    async def getInvestmentRecommendations(self, userId: int, riskProfile: str) -> InvestmentRecommendationsResponse:
        is_new = await self._is_new_customer(userId)
        if is_new:
            return InvestmentRecommendationsResponse(
                recommendations=[
                    "Focus on building an emergency fund first.",
                    "Learn about different asset classes (stocks, bonds, etc.)."
                ],
                isNewCustomer=True
            )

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
            return InvestmentRecommendationsResponse(recommendations=recommendations['recommendations'], isNewCustomer=False)
        except Exception as e:
            return InvestmentRecommendationsResponse(
                recommendations=[
                    "Consider investing in a diversified index fund.",
                    "Look into government bonds for lower-risk returns.",
                ],
                isNewCustomer=False
            )

    async def calculateFinancialHealthScore(self, userId: int) -> FinancialHealthScoreResponse:
        is_new = await self._is_new_customer(userId)
        current_time = datetime.utcnow()

        if is_new:
            return FinancialHealthScoreResponse(
                score=50,
                status="New Customer",
                factors=["Insufficient transaction history to calculate accurate score."],
                isNewCustomer=True,
                generatedAt=current_time
            )

        # Basic logic for existing customers (can be enhanced with GenAI or more complex math)
        # For now, we'll use a simple heuristic based on savings vs spending
        start = datetime.utcnow() - timedelta(days=90)
        end = datetime.utcnow()
        transactions = await self.transactionRepository.findByUserId(userId, start, end)
        
        income = Decimal("0")
        expenses = Decimal("0")
        
        for tx in transactions:
            if tx.type == TransactionType.CREDIT:
                income += tx.amount
            else:
                expenses += tx.amount
        
        savings_rate = 0
        if income > 0:
            savings_rate = (income - expenses) / income
        
        score = 50 # Base score
        factors = []
        
        if savings_rate > 0.2:
            score += 20
            factors.append("Healthy savings rate (>20%)")
        elif savings_rate > 0.1:
            score += 10
            factors.append("Moderate savings rate (10-20%)")
        elif savings_rate < 0:
            score -= 10
            factors.append("Expenses exceed income")
            
        # Random variation for demo purposes if data is static
        # In real app, check debt, consistency, etc.
        
        status = "Fair"
        if score >= 80:
            status = "Excellent"
        elif score >= 70:
            status = "Good"
        elif score < 50:
            status = "Needs Improvement"
            
        return FinancialHealthScoreResponse(
            score=int(score),
            status=status,
            factors=factors if factors else ["Stable financial activity"],
            isNewCustomer=False,
            generatedAt=current_time
        )
