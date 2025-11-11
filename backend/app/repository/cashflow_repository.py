from __future__ import annotations
from datetime import date, datetime, timedelta
from typing import List
import uuid
import random

from ..schemas.cashflow_schema import CashFlowData


class CashFlowRepository:
    """
    In-memory mock repository for cash flow data.
    This mirrors the style of other dummy repositories already present.
    """

    def __init__(self):
        self._storage: List[CashFlowData] = []
        self._seed_demo_data()

    def _seed_demo_data(self) -> None:
        if self._storage:
            return
        today = date.today()
        for branch_id in ["BR-001", "BR-002", "BR-003"]:
            balance = 100000.0
            for i in range(60):
                d = today - timedelta(days=60 - i)
                inflow = random.uniform(5000, 20000)
                outflow = random.uniform(3000, 18000)
                balance += inflow - outflow
                self._storage.append(
                    CashFlowData(
                        dataId=str(uuid.uuid4()),
                        branchId=branch_id,
                        date=d,
                        cashInflow=round(inflow, 2),
                        cashOutflow=round(outflow, 2),
                        closingBalance=round(balance, 2),
                    )
                )

    async def save(self, data: CashFlowData) -> CashFlowData:
        self._storage.append(data)
        return data

    async def findByBranch(self, branchId: str, start: date, end: date) -> List[CashFlowData]:
        return [
            d for d in self._storage
            if d.branchId == branchId and start <= d.date <= end
        ]

