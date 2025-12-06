from __future__ import annotations
from datetime import date
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from ..models.cashflow_model import CashFlow
from ..schemas.cashflow_schema import CashFlowData


class CashFlowRepository:
    """
    Repository for accessing cash flow data from the database.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def save(self, data: CashFlowData) -> CashFlowData:
        db_item = CashFlow(
            dataId=data.dataId,
            branchId=data.branchId,
            date=data.date,
            cashInflow=data.cashInflow,
            cashOutflow=data.cashOutflow,
            closingBalance=data.closingBalance
        )
        self.db.add(db_item)
        await self.db.commit()
        await self.db.refresh(db_item)
        return data

    async def findByBranch(self, branchId: str, start: date, end: date) -> List[CashFlowData]:
        stmt = select(CashFlow).where(
            and_(
                CashFlow.branchId == branchId,
                CashFlow.date >= start,
                CashFlow.date <= end
            )
        ).order_by(CashFlow.date)
        
        result = await self.db.execute(stmt)
        rows = result.scalars().all()
        
        return [
            CashFlowData(
                dataId=row.dataId,
                branchId=row.branchId,
                date=row.date,
                cashInflow=row.cashInflow,
                cashOutflow=row.cashOutflow,
                closingBalance=row.closingBalance
            )
            for row in rows
        ]

