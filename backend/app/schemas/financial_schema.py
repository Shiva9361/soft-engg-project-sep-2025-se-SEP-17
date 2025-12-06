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
    isNewCustomer: bool = False


class PersonalizedTipsResponse(BaseModel):
    tips: List[FinancialTip]
    total: int = Field(..., ge=0)
    isNewCustomer: bool = False


class SavingSuggestionsResponse(BaseModel):
    suggestions: List[str]
    isNewCustomer: bool = False


class InvestmentRecommendationsResponse(BaseModel):
    recommendations: List[str]
    isNewCustomer: bool = False


class FinancialHealthScoreResponse(BaseModel):
    score: int = Field(..., ge=0, le=100, description="Financial Health Score (0-100)")
    status: str = Field(..., description="Health status (e.g., Excellent, Good, Fair, Needs Improvement)")
    factors: List[str] = Field(description="Key factors influencing the score")
    isNewCustomer: bool = False
    generatedAt: datetime


class SpendingAnalysisRequest(BaseModel):
    startDate: date
    endDate: date
