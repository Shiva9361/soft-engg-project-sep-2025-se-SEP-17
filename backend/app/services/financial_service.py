from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Dict, List
import random

from ..repository.financial_repository import TransactionRepository, FinancialTipRepository
from ..schemas.financial_schema import (
    PersonalizedTipsResponse,
    SpendingAnalysis,
    SavingSuggestionsResponse,
    InvestmentRecommendationsResponse,
)
from ..enums.financial_enum import TransactionType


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
        self.aiService = None  # Placeholder for future AI integration

    async def generatePersonalizedTips(self, userId: int) -> PersonalizedTipsResponse:
        tips = await self.tipRepository.findByUserId(userId)
        sorted_tips = sorted(tips, key=lambda tip: (tip.priority, tip.generatedAt))
        return PersonalizedTipsResponse(tips=sorted_tips[:5], total=len(sorted_tips))

    async def analyzeSpendingPattern(self, userId: int, start: datetime, end: datetime) -> SpendingAnalysis:
        transactions = await self.transactionRepository.findByUserId(userId, start, end)
        total_spent = Decimal("0")
        breakdown: Dict[str, Decimal] = {}

        for tx in transactions:
            if tx.type == TransactionType.DEBIT:
                total_spent += tx.amount
            breakdown[tx.category] = breakdown.get(tx.category, Decimal("0")) + tx.amount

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
            categoryBreakdown={k: Decimal(str(round(v, 2))) for k, v in breakdown.items()},
            trends=trends,
            anomalies=anomalies[:3],
        )

    async def getSavingSuggestions(self, userId: int) -> SavingSuggestionsResponse:
        suggestions = [
            "Set a 20% monthly savings goal relative to take-home pay.",
            "Review recurring subscriptions every quarter to remove unused ones.",
            "Increase emergency fund contributions by ₹1,000 each month.",
            "Automate monthly transfers to savings to build consistency.",
        ]
        random.shuffle(suggestions)
        return SavingSuggestionsResponse(suggestions=suggestions[:3])

    async def getInvestmentRecommendations(self, userId: int, riskProfile: str) -> InvestmentRecommendationsResponse:
        base_recommendations = {
            "conservative": [
                "Focus on recurring deposits and short-term debt mutual funds.",
                "Maintain a 6-month emergency corpus before new investments.",
            ],
            "moderate": [
                "Use balanced hybrid funds with ~60/40 equity-debt allocation.",
                "Diversify via low-cost index funds using SIPs.",
            ],
            "aggressive": [
                "Increase SIP amounts in equity funds during market dips.",
                "Add diversified international index funds for growth.",
            ],
        }
        profile = riskProfile.lower()
        return InvestmentRecommendationsResponse(
            recommendations=base_recommendations.get(profile, base_recommendations["moderate"])
        )