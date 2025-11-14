from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from ..enums.admin_enum import AlertSeverity
from ..models.admin_model import DashboardMetrics, ActivityLog, FraudAlert
from decimal import Decimal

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
    totalRevenue: Decimal = Field(..., description="Aggregated revenue/value for Reports screen.")
    totalCustomers: int = Field(..., description="Total customers")
    activeLoans: Optional[int] = Field(None, description="Total active loans")
    class Config:
        # Use the modern configuration for Pydantic v2
        from_attributes = True

class ActivityLogResponse(BaseModel):
    logId: int # Change to int/DB type
    userId: int # Change to int/DB type
    action: str
    resourceType: str
    resourceId: Optional[str] = None
    timestamp: datetime
    ipAddress: Optional[str] = None
    metaData: Dict[str, Any]

    class Config:
        # Use the modern configuration for Pydantic v2
        from_attributes = True

class FraudAlertResponse(FraudAlert):
    class Config:
        from_attributes = True

class ActivityLogListResponse(BaseModel):
    """FIXED: Response schema for list of activity logs."""
    logs: List[ActivityLogResponse]
    total: int
    class Config:
        from_attributes = True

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

