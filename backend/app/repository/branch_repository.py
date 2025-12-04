from typing import Optional, List, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc, func, extract
from datetime import datetime, date, timedelta

from ..models.branch_model import Branch, BranchCrowdData
from ..enums.branch_enum import CrowdLevel
import math

# --- Haversine Distance Utility ---
def haversine(lat1, lon1, lat2, lon2):
    """
    Calculate the great-circle distance between two points on the earth
    (specified in decimal degrees).
    """
    R = 6371.0 # Earth radius in kilometers

    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)

    dlon = lon2_rad - lon1_rad
    dlat = lat2_rad - lat1_rad

    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    distance = R * c
    return distance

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
    async def findNearby(self, lat: float, lon: float, radius: float) -> List[Tuple[Branch, float]]:
        result = await self.db.execute(select(Branch))
        all_branches = result.scalars().all()
        
        nearby_branches_with_distance: List[Tuple[Branch, float]] = []
        
        # 2. Filter branches in Python using the Haversine formula
        for branch in all_branches:
            distance = haversine(
                lat1=lat,
                lon1=lon,
                lat2=branch.latitude,
                lon2=branch.longitude
            )
            
            # Use the requested radius for filtering
            if distance <= radius:
                # Add a temporary attribute for debugging/sorting if needed
                # branch.distance = distance 
                nearby_branches_with_distance.append((branch, distance))

            # branch.branch_distance = round(distance,2)
                
        return nearby_branches_with_distance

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




    
