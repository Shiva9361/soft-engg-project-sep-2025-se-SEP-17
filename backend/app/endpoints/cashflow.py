from datetime import date
from typing import List
from fastapi import APIRouter, Query, Depends

from ..schemas.cashflow_schema import (
    CashFlowData,
    CashFlowForecast,
    ForecastRequest,
    ForecastResponse,
)
from ..services.cashflow_service import CashFlowForecastingService
from ..dependencies import get_cashflow_service
from .users import get_current_user


router = APIRouter(
    prefix="/cashflow",
    tags=["Cash Flow Forecasting"],
    dependencies=[Depends(get_current_user)]
)

@router.get(
    "/historical",
    response_model=List[CashFlowData],
    summary="Get historical cash flow data for a branch"
)
async def get_historical_data(
    branchId: str = Query(..., description="Stock symbol (e.g., IBM) to use as a proxy for branch ID"),
    start_date: date = Query(...),
    end_date: date = Query(...),
    service: CashFlowForecastingService = Depends(get_cashflow_service)
):
    return await service.getHistoricalData(branchId, start_date, end_date)


@router.get(
    "/high-demand",
    response_model=List[date],
    summary="Identify high-demand days based on recent inflows"
)
async def get_high_demand_days(
    branchId: str = Query(..., description="Stock symbol (e.g., IBM) to use as a proxy for branch ID"),
    service: CashFlowForecastingService = Depends(get_cashflow_service)
):
    return await service.identifyHighDemandPeriods(branchId)


@router.get(
    "/recommendations",
    response_model=List[str],
    summary="Operational recommendations based on recent demand"
)
async def get_recommendations(
    branchId: str = Query(..., description="Stock symbol (e.g., IBM) to use as a proxy for branch ID"),
    service: CashFlowForecastingService = Depends(get_cashflow_service)
):
    return await service.getRecommendations(branchId)


@router.post(
    "/forecast",
    response_model=ForecastResponse,
    summary="Generate a cash flow forecast"
)
async def generate_forecast(
    request: ForecastRequest,
    service: CashFlowForecastingService = Depends(get_cashflow_service)
):
    items: List[CashFlowForecast] = await service.generateForecast(
        request.branchId, request.forecastStart, request.forecastEnd
    )
    return ForecastResponse(items=items, total=len(items))

