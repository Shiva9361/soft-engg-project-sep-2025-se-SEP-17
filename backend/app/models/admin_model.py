from datetime import datetime
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from ..enums.admin_enum import AlertSeverity

# --- DashboardMetrics Model ---
class DashboardMetrics(BaseModel):
    """Represents a snapshot of key performance indicators for the dashboard."""
    metricsId: str = Field(..., description="Unique identifier for the metrics record")
    timestamp: datetime = Field(..., description="When the metrics were recorded")
    activeUsers: int = Field(..., description="Number of active users")
    totalTransactions: int = Field(..., description="Total number of transactions")
    fraudAlertsCount: int = Field(..., description="Count of fraud alerts")
    loanApplicationsCount: int = Field(..., description="Count of loan applications")
    systemHealth: str = Field(..., description="Overall system health status")

    class Config:
        from_attributes = True

# --- ActivityLog Model ---
class ActivityLog(BaseModel):
    """Records user and system activities."""
    logId: str = Field(..., description="Unique identifier for the log entry")
    userId: str = Field(..., description="ID of the user performing the action")
    action: str = Field(..., description="Description of the action performed, e.g., 'login', 'transfer'")
    resourceType: str = Field(..., description="Type of resource affected, e.g., 'account', 'loan'")
    resourceId: str = Field(..., description="ID of the resource affected")
    timestamp: datetime = Field(..., description="When the activity occurred")
    ipAddress: str = Field(..., description="IP address from which the action originated")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional unstructured data related to the activity")

    class Config:
        from_attributes = True

# --- FraudAlert Model ---
class FraudAlert(BaseModel):
    """Represents a detected fraud alert."""
    alertId: str = Field(..., description="Unique identifier for the alert")
    type: str = Field(..., description="Category of the alert, e.g., 'suspicious transaction', 'login attempt'")
    severity: AlertSeverity = Field(..., description="The severity level of the alert")
    description: str = Field(..., description="Detailed description of the alert")
    relatedEntityId: str = Field(..., description="ID of the entity related to the alert, e.g., user ID, account ID")
    timestamp: datetime = Field(..., description="When the alert was generated")
    isResolved: bool = Field(default=False, description="Indicates if the alert has been addressed")

    class Config:
        from_attributes = True

