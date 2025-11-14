from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, desc

from ..models.loan_model import LoanApplication
from ..enums.loan_enum import LoanStatus
from datetime import datetime

class LoanRepository:
    """Implements the I: LoanRepository methods."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # saveApplication(loanApplication): LoanApplication
    async def saveApplication(self, loan: LoanApplication) -> LoanApplication:
        """Handles both creation and update."""
        self.db.add(loan)
        await self.db.commit()
        await self.db.refresh(loan)
        return loan
    
    async def get_all_loans(self) -> List[LoanApplication]:
        """Fetches all user records from the database."""
        result = await self.db.execute(
            select(LoanApplication)
        )
        return result.scalars().all()

    # findById(id): LoanApplication
    async def findById(self, application_id: int) -> Optional[LoanApplication]:
        result = await self.db.execute(
            select(LoanApplication).filter(LoanApplication.applicationId == application_id)
        )
        return result.scalar_one_or_none()

    # findByUserId(userId): List<LoanApplication>
    async def findByUserId(self, user_id: int) -> List[LoanApplication]:
        result = await self.db.execute(
            select(LoanApplication)
            .filter(LoanApplication.userId == user_id)
            .order_by(desc(LoanApplication.appliedAt))
        )
        return result.scalars().all()

    # updateStatus(id, status): void
    async def updateStatus(self, application_id: int, status: LoanStatus) -> None:
        await self.db.execute(
            update(LoanApplication)
            .where(LoanApplication.applicationId == application_id)
            .values(status=status, processedAt=datetime.utcnow().replace(tzinfo=None))
        )
        await self.db.commit()