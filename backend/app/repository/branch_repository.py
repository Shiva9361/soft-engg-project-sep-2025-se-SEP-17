from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc, func, extract
from datetime import datetime, date, timedelta

from ..models.branch_model import Branch, BranchCrowdData
from ..enums.branch_enum import CrowdLevel

class BranchRepository:
    """I: BranchRepository and I: CrowdDataRepository persistence."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # --- Branch CRUD ---

    # findById(id): Branch
    async def findById(self, branch_id: int) -> Optional[Branch]:
        result = await self.db.execute(
            select(Branch).filter(Branch.branchId == branch_id)
        )
        return result.scalar_one_or_none()

    # findAll(): List<Branch>
    async def findAll(self) -> List[Branch]:
        result = await self.db.execute(select(Branch))
        return result.scalars().all()

    # save(branch: Branch): Branch (Covers create/update)
    async def save(self, branch: Branch) -> Branch:
        self.db.add(branch)
        await self.db.commit()
        await self.db.refresh(branch)
        return branch
    
    # findNearby(lat, lon, radius): List<Branch> (Simplified for development)
    async def findNearby(self, lat: float, lon: float, radius: float) -> List[Branch]:
        """
        MOCK: Finds all branches within a large radius (simplifies distance calculation
        which is typically handled by PostGIS/database functions).
        """
        # We simply fetch all for now, you would replace this with a haversine formula
        # or PostGIS integration in production.
        return await self.findAll() 

    # --- CrowdData Persistence (I: CrowdDataRepository) ---

    # save(data): BranchCrowdData
    async def saveCrowdData(self, data: BranchCrowdData) -> BranchCrowdData:
        self.db.add(data)
        await self.db.commit()
        await self.db.refresh(data)
        return data

    # findByBranch(branchId, dateRange): List<BranchCrowdData>
    async def findHistoricalCrowdData(self, branch_id: int, start_date: datetime, end_date: datetime) -> List[BranchCrowdData]:
        result = await self.db.execute(
            select(BranchCrowdData)
            .filter(BranchCrowdData.branchId == branch_id)
            .filter(BranchCrowdData.timestamp.between(start_date, end_date))
            .order_by(desc(BranchCrowdData.timestamp))
        )
        return result.scalars().all()
    
    # getLatestCrowdData(branchId): Optional<BranchCrowdData> (Helper)
    async def getLatestCrowdData(self, branch_id: int) -> Optional[BranchCrowdData]:
        result = await self.db.execute(
            select(BranchCrowdData)
            .filter(BranchCrowdData.branchId == branch_id)
            .order_by(desc(BranchCrowdData.timestamp))
            .limit(1)
        )
        return result.scalar_one_or_none()


# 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

# Copy-Item "C:\Users\Ayesha\Desktop\SE\SE_Project\*" "C:\Users\Ayesha\Desktop\SE\SE_Project\soft-engg-project-sep-2025-se-SEP-17\backend\" -Recurse




    
