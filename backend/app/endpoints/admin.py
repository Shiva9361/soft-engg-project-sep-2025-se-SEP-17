# app/routers/admin.py (FIXED ENDPOINT)
from fastapi import APIRouter, Depends, Query, HTTPException, status
from typing import Optional, List
from datetime import datetime, timedelta
# Import fixed schemas
from ..schemas.admin_schema import (
    DashboardMetricsResponse, # Use the Pydantic model directly
    ActivityLogResponse,
    ReportRequest,
    ReportResponse,
    DateRange
)
from ..services.admin_service import AdminService
from ..dependencies import get_admin_service
from ..models.admin_model import ActivityLog
from .users import get_current_admin # Ensure this dependency is available

router = APIRouter(
    prefix="/admin", 
    tags=["Admin & Analytics"], 
    dependencies=[Depends(get_current_admin)] # Apply ADMIN protection
)

@router.get("/dashboard/metrics", response_model=DashboardMetricsResponse)
async def get_dashboard_metrics(
    startDate: Optional[datetime] = Query(None, description="Start date for metrics range"),
    endDate: Optional[datetime] = Query(None, description="End date for metrics range"),
    admin_service: AdminService = Depends(get_admin_service)
):
    """(C: AdminService.getDashboardMetrics) Get dashboard metrics for the current period."""
    # Since we calculate metrics dynamically, date range is mostly ignored, 
    # but we pass it if needed for future implementation
    date_range = None
    if startDate and endDate:
        date_range = DateRange(startDate=startDate, endDate=endDate)
    
    return await admin_service.getDashboardMetrics(date_range)

@router.get("/users/{user_id}/activity", response_model=List[ActivityLogResponse])
async def get_user_activity(
    user_id: str,
    startDate: Optional[datetime] = Query(None, description="Start date for activity range"),
    endDate: Optional[datetime] = Query(None, description="End date for activity range"),
    admin_service: AdminService = Depends(get_admin_service)
):
    """(C: AdminService.getUserActivity) Get activity logs for a specific user."""
    date_range = None
    if startDate and endDate:
        date_range = DateRange(startDate=startDate, endDate=endDate)
    
    logs = await admin_service.getUserActivity(user_id, date_range)
    # Convert list of SQLAlchemy models to list of Pydantic models for response
    return [ActivityLogResponse.model_validate(log) for log in logs] 


@router.post("/reports/generate", response_model=ReportResponse)
async def generate_report(
    report_request: ReportRequest,
    admin_service: AdminService = Depends(get_admin_service)
):
    """(C: AdminService.generateReport) Generate a report (e.g., Monthly/Quarterly)."""
    # Assuming reportType in ReportRequest is either "Monthly", "Quarterly", or "system_metrics"
    return await admin_service.generateReport(
        report_request.reportType,
        report_request.parameters
    )