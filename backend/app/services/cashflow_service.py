from __future__ import annotations
from datetime import date, datetime, timedelta
from typing import List
import uuid
import statistics

from ..repository.cashflow_repository import CashFlowRepository
from ..schemas.cashflow_schema import CashFlowData, CashFlowForecast


class CashFlowForecastingService:
    """
    Service implementing dummy logic for cash flow forecasting.
    No external AI integration is used; all values are heuristic/mock.
    """

    def __init__(self, cashflow_repository: CashFlowRepository):
        self.cashflow_repository = cashflow_repository

    async def getHistoricalData(self, branchId: str, start: date, end: date) -> List[CashFlowData]:
        return await self.cashflow_repository.findByBranch(branchId, start, end)

    async def identifyHighDemandPeriods(self, branchId: str) -> List[date]:
        today = date.today()
        past_start = today - timedelta(days=30)
        history = await self.getHistoricalData(branchId, past_start, today)
        if not history:
            return []
        avg_inflow = statistics.mean([h.cashInflow for h in history])
        threshold = avg_inflow * 1.25
        return [h.date for h in history if h.cashInflow >= threshold]

    async def getRecommendations(self, branchId: str) -> List[str]:
        high_demand_days = await self.identifyHighDemandPeriods(branchId)
        recs: List[str] = []
        if high_demand_days:
            recs.append("Increase cash reserves on peak days.")
        recs.append("Schedule staff for early hours to prepare cash drawers.")
        recs.append("Encourage large withdrawals to be pre-booked.")
        return recs

    async def generateForecast(self, branchId: str, forecastStart: date, forecastEnd: date) -> List[CashFlowForecast]:
        # Use a simple heuristic: predictedDemand = avg(last 14 days inflow) adjusted per weekday
        hist_start = forecastStart - timedelta(days=21)
        baseline_hist = await self.getHistoricalData(branchId, hist_start, forecastStart - timedelta(days=1))
        if not baseline_hist:
            return []
        last_14 = sorted(baseline_hist, key=lambda h: h.date)[-14:]
        base_avg = statistics.mean([h.cashInflow for h in last_14])
        weekday_factor = {
            0: 1.05,  # Mon
            1: 1.00,
            2: 1.00,
            3: 1.02,
            4: 1.10,  # Fri
            5: 0.95,  # Sat
            6: 0.90,  # Sun
        }
        recs = await self.getRecommendations(branchId)
        items: List[CashFlowForecast] = []
        d = forecastStart
        while d <= forecastEnd:
            factor = weekday_factor.get(d.weekday(), 1.0)
            predicted = round(base_avg * factor, 2)
            items.append(
                CashFlowForecast(
                    forecastId=str(uuid.uuid4()),
                    branchId=branchId,
                    forecastDate=d,
                    predictedDemand=predicted,
                    confidence=0.7,
                    factors=["14-day average", f"weekday-factor:{factor}"],
                    recommendations=recs,
                    generatedAt=datetime.utcnow(),
                )
            )
            d += timedelta(days=1)
        return items

