from __future__ import annotations
from datetime import date, datetime, timedelta
from typing import List, Dict
import uuid
import statistics
from alpha_vantage.async_support.timeseries import TimeSeries
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field

from ..repository.cashflow_repository import CashFlowRepository
from ..schemas.cashflow_schema import CashFlowData, CashFlowForecast
from ..config import settings

# --- MONKEYPATCH START ---
# Fix for "unexpected keyword argument 'reasoning_format'"
# langchain-groq v0.2.0+ passes 'reasoning_format' which groq<0.11.0 doesn't support.
try:
    import groq.resources.chat.completions
    original_create = groq.resources.chat.completions.AsyncCompletions.create

    async def safe_create(self, *args, **kwargs):
        if 'reasoning_format' in kwargs:
            del kwargs['reasoning_format']
        return await original_create(self, *args, **kwargs)

    groq.resources.chat.completions.AsyncCompletions.create = safe_create
    print("Applied monkeypatch for groq.AsyncCompletions.create")
except ImportError:
    pass
except Exception as e:
    print(f"Failed to apply monkeypatch: {e}")
# --- MONKEYPATCH END ---


class HighDemandPeriodsPydantic(BaseModel):
    high_demand_dates: List[date] = Field(description="A list of dates with expected high cash demand")


class RecommendationsPydantic(BaseModel):
    recommendations: List[str] = Field(description="A list of operational recommendations")


class CashFlowForecastPydantic(BaseModel):
    forecast: List[CashFlowForecast] = Field(description="A list of cash flow forecast objects")


class CashFlowForecastingService:
    """
    Service implementing cash flow forecasting using real-world data and GenAI.
    """

    def __init__(self, cashflow_repository: CashFlowRepository, settings: settings):
        self.cashflow_repository = cashflow_repository
        self.alpha_vantage_key = settings.ALPHA_VANTAGE_API_KEY
        self.langchain_chat = ChatGroq(
            temperature=0, groq_api_key=settings.GROQ_API_KEY, model_name="llama-3.1-8b-instant"
        )

    async def getHistoricalData(self, branchId: str, start: date, end: date) -> List[CashFlowData]:
        """Fetches historical data from Alpha Vantage for a given stock symbol (used as a proxy for branchId)."""
        # if not self.alpha_vantage_key:
        #     return await self.cashflow_repository.findByBranch(branchId, start, end)

        # ts = TimeSeries(key=self.alpha_vantage_key, output_format='pandas')
        # try:
        #     data, _ = await ts.get_daily_adjusted(symbol=branchId, outputsize='full')
        #     await ts.close()
            
        #     # Convert the data to the CashFlowData schema
        #     cashflow_data = []
        #     for index, row in data.iterrows():
        #         current_date = index.date()
        #         if start <= current_date <= end:
        #             cashflow_data.append(
        #                 CashFlowData(
        #                     dataId=str(uuid.uuid4()),
        #                     branchId=branchId,
        #                     date=current_date,
        #                     cashInflow=row['1. open'],
        #                     cashOutflow=row['4. close'],
        #                     closingBalance=row['5. adjusted close'],
        #                 )
        #             )
        #     return cashflow_data
        # except Exception as e:
        #     print(f"Error fetching data from Alpha Vantage: {e}")
        return await self.cashflow_repository.findByBranch(branchId, start, end)

    async def identifyHighDemandPeriods(self, branchId: str) -> List[date]:
        today = date.today()
        past_start = today - timedelta(days=90)
        history = await self.getHistoricalData(branchId, past_start, today)

        if not history:
            return []

        history_str = "\n".join(
            [f"Date: {h.date}, Inflow: {h.cashInflow}, Outflow: {h.cashOutflow}" for h in history]
        )

        parser = JsonOutputParser(pydantic_object=HighDemandPeriodsPydantic)
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are an AI assistant that identifies high-demand periods from historical cash flow data. Provide the response in JSON format.",
                ),
                (
                    "user",
                    "Historical Data:\n{history}\n\n"
                    "Based on this data, identify the dates with unusually high cash inflow, which you will consider as 'high demand' periods.\n\n"
                    "{format_instructions}",
                ),
            ]
        )
        chain = prompt | self.langchain_chat | parser

        try:
            response_data = await chain.ainvoke(
                {"history": history_str, "format_instructions": parser.get_format_instructions()}
            )
            return response_data["high_demand_dates"]
        except Exception as e:
            print(f"Error identifying high demand periods with GenAI: {e}")
            # Fallback to simple statistical method
            avg_inflow = statistics.mean([h.cashInflow for h in history])
            threshold = avg_inflow * 1.25
            return [h.date for h in history if h.cashInflow >= threshold]

    async def getRecommendations(self, branchId: str) -> List[str]:
        high_demand_days = await self.identifyHighDemandPeriods(branchId)

        parser = JsonOutputParser(pydantic_object=RecommendationsPydantic)
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are an AI assistant that provides operational recommendations based on high-demand periods. Provide the response in JSON format.",
                ),
                (
                    "user",
                    "High-Demand Days: {high_demand_days}\n\n"
                    "Based on these high-demand days, provide three operational recommendations for a bank branch to manage cash flow effectively.\n\n"
                    "{format_instructions}",
                ),
            ]
        )
        chain = prompt | self.langchain_chat | parser

        try:
            response_data = await chain.ainvoke(
                {
                    "high_demand_days": high_demand_days,
                    "format_instructions": parser.get_format_instructions(),
                }
            )
            return response_data["recommendations"]
        except Exception as e:
            print(f"Error generating recommendations with GenAI: {e}")
            # Fallback recommendations
            recs: List[str] = []
            if high_demand_days:
                recs.append("Increase cash reserves on peak days.")
            recs.append("Schedule staff for early hours to prepare cash drawers.")
            recs.append("Encourage large withdrawals to be pre-booked.")
            return recs

    async def generateForecast(self, branchId: str, forecastStart: date, forecastEnd: date) -> List[CashFlowForecast]:
        hist_start = forecastStart - timedelta(days=90)
        history = await self.getHistoricalData(branchId, hist_start, forecastStart - timedelta(days=1))

        if not history:
            return []

        history_str = "\n".join(
            [f"Date: {h.date}, Inflow: {h.cashInflow}, Outflow: {h.cashOutflow}" for h in history]
        )

        parser = JsonOutputParser(pydantic_object=CashFlowForecastPydantic)
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are an AI assistant that forecasts cash flow based on historical data. Provide the response in JSON format.",
                ),
                (
                    "user",
                    "Historical Data:\n{history}\n\n"
                    "Generate a cash flow forecast from {forecast_start} to {forecast_end}. "
                    "For each day, provide the predicted demand, confidence level, influencing factors, and recommendations.\n\n"
                    "{format_instructions}",
                ),
            ]
        )
        chain = prompt | self.langchain_chat | parser

        try:
            response_data = await chain.ainvoke(
                {
                    "history": history_str,
                    "forecast_start": forecastStart.isoformat(),
                    "forecast_end": forecastEnd.isoformat(),
                    "format_instructions": parser.get_format_instructions(),
                }
            )
            return [CashFlowForecast(**item) for item in response_data["forecast"]]
        except Exception as e:
            print(f"Error generating forecast with GenAI: {e}")
            # Fallback to simple heuristic
            last_14 = sorted(history, key=lambda h: h.date)[-14:]
            base_avg = statistics.mean([h.cashInflow for h in last_14])
            weekday_factor = {0: 1.05, 1: 1.00, 2: 1.00, 3: 1.02, 4: 1.10, 5: 0.95, 6: 0.90}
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

