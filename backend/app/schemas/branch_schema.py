from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, List

from ..enums.branch_enum import CrowdLevel

# --- BranchCrowdData Schemas ---

class BranchCrowdDataBase(BaseModel):
    crowdLevel: CrowdLevel
    predictedWaitTime: int = Field(..., description="Wait time in minutes.")
    occupancyRate: float

class BranchCrowdDataResponse(BranchCrowdDataBase):
    dataId: int
    branchId: int
    timestamp: datetime

    class Config:
        from_attributes = True

# --- Branch Schemas ---

class BranchBase(BaseModel):
    branchName: str
    address: str
    latitude: float
    longitude: float
    workingHours: Dict[str, str] = Field(..., description="Map of day to hours (e.g., {'Mon': '9:00-17:00'}).")
    services: List[str] = Field(..., description="List of services available (e.g., 'ATM', 'Loans').")
    contactNumber: str

class BranchCreate(BranchBase):
    pass

class BranchResponse(BranchBase):
    branchId: int
    branch_distance: Optional[float]=None
    
    # Optional: Attach current crowd data for the locator map
    currentCrowd: Optional[BranchCrowdDataResponse] = None

    class Config:
        from_attributes = True