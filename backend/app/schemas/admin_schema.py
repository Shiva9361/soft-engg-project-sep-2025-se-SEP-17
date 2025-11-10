from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from ..enums.admin_enum import AlertSeverity
from ..models.admin_model import DashboardMetrics, ActivityLog, FraudAlert

# --- Request Schemas ---
class DateRange(BaseModel):
    """Date range for filtering queries."""
    startDate: datetime = Field(..., description="Start date of the range")
    endDate: datetime = Field(..., description="End date of the range")

class ReportRequest(BaseModel):
    """Request schema for report generation."""
    reportType: str = Field(..., description="Type of report to generate")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Additional parameters for the report")

# --- Response Schemas ---
class DashboardMetricsResponse(DashboardMetrics):
    """Response schema for dashboard metrics."""
    pass

class ActivityLogResponse(ActivityLog):
    """Response schema for activity log."""
    pass

class FraudAlertResponse(FraudAlert):
    """Response schema for fraud alert."""
    pass

class ActivityLogListResponse(BaseModel):
    """Response schema for list of activity logs."""
    logs: List[ActivityLogResponse]
    total: int

class FraudAlertListResponse(BaseModel):
    """Response schema for list of fraud alerts."""
    alerts: List[FraudAlertResponse]
    total: int

class ReportResponse(BaseModel):
    """Response schema for generated report."""
    reportId: str
    reportType: str
    generatedAt: datetime
    data: Dict[str, Any]
    format: str = "json"

