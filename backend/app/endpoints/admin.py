from fastapi import APIRouter, Depends, Query
from typing import Optional
from datetime import datetime, timedelta
from ..schemas.admin_schema import (
    DashboardMetricsResponse,
    ActivityLogListResponse,
    FraudAlertListResponse,
    ReportRequest,
    ReportResponse,
    DateRange
)
from ..services.admin_service import AdminService
from ..dependencies import get_admin_service

router = APIRouter(prefix="/admin", tags=["Admin & Analytics"])

@router.get("/dashboard/metrics", response_model=DashboardMetricsResponse)
async def get_dashboard_metrics(
    startDate: Optional[datetime] = Query(None, description="Start date for metrics range"),
    endDate: Optional[datetime] = Query(None, description="End date for metrics range"),
    admin_service: AdminService = Depends(get_admin_service)
):
    """
    (C: AdminService.getDashboardMetrics) Get dashboard metrics for a specified date range.
    If no date range is provided, returns the latest metrics.
    """
    date_range = None
    if startDate and endDate:
        date_range = DateRange(startDate=startDate, endDate=endDate)
    elif startDate:
        # If only start date provided, use current time as end date
        date_range = DateRange(startDate=startDate, endDate=datetime.now())
    elif endDate:
        # If only end date provided, use 30 days before as start date
        date_range = DateRange(startDate=endDate - timedelta(days=30), endDate=endDate)
    
    return await admin_service.getDashboardMetrics(date_range)

@router.get("/users/{user_id}/activity", response_model=ActivityLogListResponse)
async def get_user_activity(
    user_id: str,
    startDate: Optional[datetime] = Query(None, description="Start date for activity range"),
    endDate: Optional[datetime] = Query(None, description="End date for activity range"),
    admin_service: AdminService = Depends(get_admin_service)
):
    """
    (C: AdminService.getUserActivity) Get activity logs for a specific user within a date range.
    """
    date_range = None
    if startDate and endDate:
        date_range = DateRange(startDate=startDate, endDate=endDate)
    elif startDate:
        date_range = DateRange(startDate=startDate, endDate=datetime.now())
    elif endDate:
        date_range = DateRange(startDate=endDate - timedelta(days=30), endDate=endDate)
    
    logs = await admin_service.getUserActivity(user_id, date_range)
    return ActivityLogListResponse(logs=logs, total=len(logs))

@router.post("/reports/generate", response_model=ReportResponse)
async def generate_report(
    report_request: ReportRequest,
    admin_service: AdminService = Depends(get_admin_service)
):
    """
    (C: AdminService.generateReport) Generate a report based on report type and parameters.
    """
    return await admin_service.generateReport(
        report_request.reportType,
        report_request.parameters
    )

@router.get("/fraud/alerts", response_model=FraudAlertListResponse)
async def get_fraud_alerts(
    startDate: Optional[datetime] = Query(None, description="Start date for alerts range"),
    endDate: Optional[datetime] = Query(None, description="End date for alerts range"),
    admin_service: AdminService = Depends(get_admin_service)
):
    """
    (C: AdminService.getFraudAlerts) Get fraud alerts for a specified date range.
    """
    date_range = None
    if startDate and endDate:
        date_range = DateRange(startDate=startDate, endDate=endDate)
    elif startDate:
        date_range = DateRange(startDate=startDate, endDate=datetime.now())
    elif endDate:
        date_range = DateRange(startDate=endDate - timedelta(days=30), endDate=endDate)
    
    alerts = await admin_service.getFraudAlerts(date_range)
    return FraudAlertListResponse(alerts=alerts, total=len(alerts))

