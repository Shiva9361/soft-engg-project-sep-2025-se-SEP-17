from datetime import datetime, date
from decimal import Decimal
from typing import List, Dict
from pydantic import BaseModel, Field

from ..enums.financial_enum import TransactionType, TipCategory


class Transaction(BaseModel):
    transactionId: str
    userId: int
    accountId: int
    amount: Decimal
    type: TransactionType
    category: str
    timestamp: datetime
    description: str


class FinancialTip(BaseModel):
    tipId: str
    userId: int
    category: TipCategory
    title: str
    content: str
    priority: int
    generatedAt: datetime
    isRead: bool = False


class SpendingAnalysis(BaseModel):
    totalSpent: Decimal
    categoryBreakdown: Dict[str, Decimal]
    trends: List[str] = []
    anomalies: List[str] = []


class PersonalizedTipsResponse(BaseModel):
    tips: List[FinancialTip]
    total: int = Field(..., ge=0)


class SavingSuggestionsResponse(BaseModel):
    suggestions: List[str]


class InvestmentRecommendationsResponse(BaseModel):
    recommendations: List[str]


class SpendingAnalysisRequest(BaseModel):
    userId: int
    startDate: date
    endDate: date