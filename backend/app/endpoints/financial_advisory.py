from datetime import datetime
from fastapi import APIRouter, Depends, Query

from ..services.financial_service import FinancialAdvisoryService
from ..repository.financial_repository import TransactionRepository, FinancialTipRepository
from ..schemas.financial_schema import (
    PersonalizedTipsResponse,
    SpendingAnalysis,
    SavingSuggestionsResponse,
    InvestmentRecommendationsResponse,
    SpendingAnalysisRequest,
    FinancialHealthScoreResponse,
)
from .users import get_current_user
from ..models.user_model import User

router = APIRouter(
    prefix="/financial-advisory",
    tags=["Financial Advisory"],
    dependencies=[Depends(get_current_user)],
)


def get_financial_service() -> FinancialAdvisoryService:
    transaction_repo = TransactionRepository()
    tip_repo = FinancialTipRepository()
    return FinancialAdvisoryService(transaction_repo, tip_repo)


@router.get(
    "/tips",
    response_model=PersonalizedTipsResponse,
    summary="Get personalized financial tips "
)
async def get_personalized_tips(
    current_user: User = Depends(get_current_user),
    service: FinancialAdvisoryService = Depends(get_financial_service),
):
    return await service.generatePersonalizedTips(current_user.userId)


@router.post(
    "/spending-analysis",
    response_model=SpendingAnalysis,
    summary="Analyze spending pattern between two dates"
)
async def analyze_spending(
    request: SpendingAnalysisRequest,
    current_user: User = Depends(get_current_user),
    service: FinancialAdvisoryService = Depends(get_financial_service),
):
    print(request)
    start = datetime.combine(request.startDate, datetime.min.time())
    end = datetime.combine(request.endDate, datetime.max.time())
    return await service.analyzeSpendingPattern(current_user.userId, start, end)


@router.get(
    "/savings",
    response_model=SavingSuggestionsResponse,
    summary="Get saving suggestions"
)
async def get_saving_suggestions(
    current_user: User = Depends(get_current_user),
    service: FinancialAdvisoryService = Depends(get_financial_service),
):
    return await service.getSavingSuggestions(current_user.userId)


@router.get(
    "/investment-recommendations",
    response_model=InvestmentRecommendationsResponse,
    summary="Get investment recommendations based on risk profile"
)
async def get_investment_recommendations(
    riskProfile: str = Query(
        "moderate", description="Risk appetite: conservative, moderate, aggressive"),
    current_user: User = Depends(get_current_user),
    service: FinancialAdvisoryService = Depends(get_financial_service),
):
    return await service.getInvestmentRecommendations(current_user.userId, riskProfile)


@router.get(
    "/health-score",
    response_model=FinancialHealthScoreResponse,
    summary="Get financial health score"
)
async def get_financial_health_score(
    current_user: User = Depends(get_current_user),
    service: FinancialAdvisoryService = Depends(get_financial_service),
):
    return await service.calculateFinancialHealthScore(current_user.userId)
