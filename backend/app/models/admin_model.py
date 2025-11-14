from datetime import datetime, timezone
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from ..enums.admin_enum import AlertSeverity
from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from ..database import Base

def naive_utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)

# --- DashboardMetrics Model ---
class DashboardMetrics(BaseModel):
    """Represents a snapshot of key performance indicators for the dashboard."""
    metricsId: str = Field(..., description="Unique identifier for the metrics record")
    timestamp: datetime = Field(..., description="When the metrics were recorded")
    activeUsers: int = Field(..., description="Number of active users")
    totalTransactions: int = Field(..., description="Total number of transactions")
    loanApplicationsCount: int = Field(..., description="Count of loan applications")
    systemHealth: str = Field(..., description="Overall system health status")

    class Config:
        from_attributes = True

# --- ActivityLog Model ---
class ActivityLog(Base):
    __tablename__ = "activity_logs"
    
    # Use Integer for primary key and Foreign key for userId
    logId: Mapped[int] = mapped_column("id", primary_key=True)
    userId: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True) 
    
    action: Mapped[str] = mapped_column(String) 
    resourceType: Mapped[str] = mapped_column(String) 
    resourceId: Mapped[Optional[str]] = mapped_column(String, nullable=True) 
    
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=naive_utcnow, index=True)
    ipAddress: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    metaData: Mapped[Dict[str, Any]] = mapped_column(JSON, default={})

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

