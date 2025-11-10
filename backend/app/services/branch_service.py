from fastapi import HTTPException, status
from typing import List, Optional, Tuple
from datetime import datetime, date, timedelta, time, timezone
import random

from ..repository.branch_repository import BranchRepository
from ..models.branch_model import Branch, BranchCrowdData
from ..schemas.branch_schema import BranchCreate
from ..enums.branch_enum import CrowdLevel

# --- C: CrowdPredictionService ---
class CrowdPredictionService:
    """Handles real-time and historical crowd analysis (AI Service interface)."""
    
    def __init__(self, branch_repo: BranchRepository):
        self.branch_repo = branch_repo
        
    # predictCrowdLevel(branchId, dateTime): CrowdLevel (MOCK)
    async def predictCrowdLevel(self, branch_id: int, date_time: datetime) -> CrowdLevel:
        """Mocks the AI prediction based on the time of day."""
        hour = date_time.hour
        
        if 11 <= hour < 14:
            return CrowdLevel.VERY_HIGH
        if 14 <= hour < 16:
            return CrowdLevel.MODERATE
        if 16 <= hour < 18:
            return CrowdLevel.HIGH
        return CrowdLevel.LOW

    # getHistoricalData(branchId, dateRange): List<BranchCrowdData>
    async def getHistoricalData(self, branch_id: int, start_date: datetime, end_date: datetime) -> List[BranchCrowdData]:
        return await self.branch_repo.findHistoricalCrowdData(branch_id, start_date, end_date)
    
    # updateRealTimeData(branchId, crowdLevel): void
    async def updateRealTimeData(self, branch_id: int, crowd_level: CrowdLevel) -> BranchCrowdData:
        """Creates a new CrowdData record for the current time."""
        # MOCK: Predict wait time based on crowd level
        wait_time_map = {
            CrowdLevel.LOW: random.randint(1, 5),
            CrowdLevel.MODERATE: random.randint(5, 15),
            CrowdLevel.HIGH: random.randint(15, 30),
            CrowdLevel.VERY_HIGH: random.randint(30, 60),
        }
        
        new_data = BranchCrowdData(
            branchId=branch_id,
            timestamp=datetime.now(timezone.utc).replace(tzinfo=None),
            crowdLevel=crowd_level,
            predictedWaitTime=wait_time_map.get(crowd_level, 5),
            occupancyRate=random.uniform(0.1, 0.9)
        )
        return await self.branch_repo.saveCrowdData(new_data)

# --- C: BranchService ---
class BranchService:
    """C: BranchService - Handles core branch lookup and optimal visit time."""
    
    def __init__(self, branch_repo: BranchRepository, crowd_prediction_service: CrowdPredictionService):
        self.branch_repo = branch_repo
        self.crowd_prediction_service = crowd_prediction_service

    # save(data: BranchCreate): Branch (Admin CRUD)
    async def save(self, branch_data: BranchCreate) -> Branch:
        new_branch = Branch(**branch_data.model_dump())
        return await self.branch_repo.save(new_branch)

    # getBranchDetails(branchId): Branch
    async def getBranchDetails(self, branch_id: int) -> Branch:
        branch = await self.branch_repo.findById(branch_id)
        if not branch:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Branch not found")
        
        # Attach latest crowd data before returning
        latest_crowd = await self.branch_repo.getLatestCrowdData(branch_id)
        
        # Manually attach data for the response schema
        if latest_crowd:
            branch.currentCrowd = latest_crowd # This requires response schema handling
            
        return branch

    # getNearbyBranches(lat, lon, radius): List<Branch>
    async def getNearbyBranches(self, lat: float, lon: float, radius: float) -> List[Branch]:
        branches = await self.branch_repo.findNearby(lat, lon, radius)
        
        # For each branch, attach the latest crowd data
        for branch in branches:
            latest_crowd = await self.branch_repo.getLatestCrowdData(branch.branchId)
            if latest_crowd:
                branch.currentCrowd = latest_crowd # Manual attachment
                
        return branches

    # getOptimalVisitTime(branchId, date): TimeSlot (MOCK)
    async def getOptimalVisitTime(self, branch_id: int, visit_date: date) -> Tuple[time, time, int]:
        """MOCKS the optimal time calculation for a given date."""
        
        # MOCK: Predict the lowest crowd time is always 8 AM to 10 AM on weekdays
        return (time(8, 0), time(10, 0), 5) # Returns (start_time, end_time, predicted_wait_minutes)