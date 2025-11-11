from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class DateRange(BaseModel):
    start_date: date
    end_date: date


class CashFlowData(BaseModel):
    dataId: str
    branchId: str
    date: date
    cashInflow: float = Field(ge=0)
    cashOutflow: float = Field(ge=0)
    closingBalance: float


class CashFlowForecast(BaseModel):
    forecastId: str
    branchId: str
    forecastDate: date
    predictedDemand: float
    confidence: float = Field(ge=0, le=1)
    factors: List[str] = []
    recommendations: List[str] = []
    generatedAt: datetime


class ForecastRequest(BaseModel):
    branchId: str
    forecastStart: date
    forecastEnd: date


class ForecastResponse(BaseModel):
    items: List[CashFlowForecast]
    total: int