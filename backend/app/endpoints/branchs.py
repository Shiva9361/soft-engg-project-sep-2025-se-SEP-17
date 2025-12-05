from fastapi import APIRouter, Depends, status, Query, HTTPException
from typing import List, Dict
from datetime import date, time

from ..schemas import branch_schema
from ..models.user_model import User
from ..dependencies import get_branch_service, get_crowd_prediction_service
from ..services.branch_service import BranchService, CrowdPredictionService
from .users import get_current_user
from ..enums.branch_enum import CrowdLevel
from ..enums.user_enum import UserRole

router = APIRouter(
    prefix="/branches",
    tags=["Branch Management & Location"],
    dependencies=[Depends(get_current_user)] # Requires authentication
)

# --- 0. GET: Get All Branches (Employee/Admin Only) ---
@router.get("/", response_model=List[branch_schema.BranchResponse])
async def get_all_branches(
    branch_service: BranchService = Depends(get_branch_service),
    current_user: User = Depends(get_current_user)
):
    """(C: BranchService.getAllBranches) Retrieves a list of all branches (Requires Employee/Admin role)."""
    # RBAC Check
    if current_user.role not in [UserRole.EMPLOYEE, UserRole.BRANCH_OFFICER, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: Requires Employee or Admin privileges."
        )
    return await branch_service.getAllBranches()

# --- 1. GET: Find Nearby Branches (Main Map View) ---
@router.get("/nearby", response_model=List[branch_schema.BranchResponse])
async def get_nearby_branches(
    lat: float = Query(..., description="User's current latitude."),
    lon: float = Query(..., description="User's current longitude."),
    radius: float = Query(5.0, description="Search radius in kilometers."),
    branch_service: BranchService = Depends(get_branch_service)
):
    """(C: BranchService.getNearbyBranches) Finds branches near the user's location with current crowd data."""
    return await branch_service.getNearbyBranches(lat, lon, radius)

# --- 2. GET: Get Single Branch Details ---
@router.get("/{branch_id}", response_model=branch_schema.BranchResponse)
async def get_branch_details(
    branch_id: int,
    branch_service: BranchService = Depends(get_branch_service)
):
    """(C: BranchService.getBranchDetails) Retrieves detailed information and current crowd data for one branch."""
    return await branch_service.getBranchDetails(branch_id)

# --- 3. GET: Get Optimal Visit Time (AI Suggestion) ---
@router.get("/{branch_id}/optimal-time", response_model=Dict[str, time | int])
async def get_optimal_visit_time(
    branch_id: int,
    visit_date: date = Query(date.today()),
    branch_service: BranchService = Depends(get_branch_service)
):
    """(C: BranchService.getOptimalVisitTime) Predicts the time slot with the lowest expected crowd."""
    start_time, end_time, wait_time = await branch_service.getOptimalVisitTime(branch_id, visit_date)
    return {
        "start_time": start_time,
        "end_time": end_time,
        "predicted_wait_minutes": wait_time
    }

# --- 4. ADMIN/INTERNAL: Update Real-Time Crowd Data ---
@router.post("/{branch_id}/crowd", status_code=status.HTTP_201_CREATED)
async def update_branch_crowd_data(
    branch_id: int,
    crowd_level: CrowdLevel,
    crowd_service: CrowdPredictionService = Depends(get_crowd_prediction_service),
    current_user: User = Depends(get_current_user)
):
    """(C: CrowdPredictionService.updateRealTimeData) Records a new real-time crowd measurement (Requires Employee/Admin role)."""
    # NOTE: Add RBAC check here: if current_user.role not in ["ADMIN", "EMPLOYEE", ...]:
    await crowd_service.updateRealTimeData(branch_id, crowd_level)
    return {"message": f"Crowd data updated for branch {branch_id}"}