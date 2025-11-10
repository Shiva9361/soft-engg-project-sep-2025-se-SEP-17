from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from ..models.admin_model import DashboardMetrics, ActivityLog, FraudAlert
from ..schemas.admin_schema import DateRange, ReportRequest, ReportResponse
from ..repository.activity_log_repository import ActivityLogRepository
from ..repository.metrics_repository import MetricsRepository
from ..services.user_service import UserService
from ..enums.admin_enum import AlertSeverity

class AdminService:
    """
    C: AdminService: Handles administrative and analytical operations.
    - userService: UserService (Dependency)
    - activityLogRepository: ActivityLogRepository (Dependency)
    - metricsRepository: MetricsRepository (Dependency)
    """

    def __init__(
        self,
        user_service: UserService,
        activity_log_repository: ActivityLogRepository,
        metrics_repository: MetricsRepository
    ):
        self.user_service = user_service
        self.activity_log_repository = activity_log_repository
        self.metrics_repository = metrics_repository
        # Dummy fraud alerts storage
        self._dummy_fraud_alerts: List[FraudAlert] = self._generate_dummy_fraud_alerts()

    def _generate_dummy_fraud_alerts(self) -> List[FraudAlert]:
        """Generate dummy fraud alerts."""
        base_time = datetime.now()
        return [
            FraudAlert(
                alertId="alert_001",
                type="suspicious_transaction",
                severity=AlertSeverity.HIGH,
                description="Unusual large transaction detected: $50,000 transfer from account acc_123",
                relatedEntityId="acc_123",
                timestamp=base_time.replace(hour=9, minute=45) - timedelta(days=1),
                isResolved=False
            ),
            FraudAlert(
                alertId="alert_002",
                type="multiple_login_attempts",
                severity=AlertSeverity.MEDIUM,
                description="Multiple failed login attempts detected from IP 192.168.1.200",
                relatedEntityId="user_5",
                timestamp=base_time.replace(hour=14, minute=20) - timedelta(days=1),
                isResolved=True
            ),
            FraudAlert(
                alertId="alert_003",
                type="suspicious_transaction",
                severity=AlertSeverity.CRITICAL,
                description="Transaction pattern anomaly: Rapid successive transfers totaling $100,000",
                relatedEntityId="acc_456",
                timestamp=base_time.replace(hour=16, minute=30) - timedelta(days=1),
                isResolved=False
            ),
            FraudAlert(
                alertId="alert_004",
                type="account_compromise",
                severity=AlertSeverity.HIGH,
                description="Account accessed from unusual location: Login from IP in different country",
                relatedEntityId="user_3",
                timestamp=base_time.replace(hour=8, minute=15),
                isResolved=False
            ),
            FraudAlert(
                alertId="alert_005",
                type="suspicious_transaction",
                severity=AlertSeverity.LOW,
                description="Minor transaction pattern deviation detected",
                relatedEntityId="acc_789",
                timestamp=base_time.replace(hour=10, minute=0),
                isResolved=False
            ),
        ]

    async def getDashboardMetrics(self, dateRange: Optional[DateRange] = None) -> DashboardMetrics:
        """
        Returns DashboardMetrics for a specified date range.
        If no date range is provided, returns the latest metrics.
        """
        if dateRange:
            metrics_list = await self.metrics_repository.findByDateRange(dateRange)
            if metrics_list:
                # Return the most recent metrics in the range
                return max(metrics_list, key=lambda m: m.timestamp)
        
        # Return latest metrics if no date range or no metrics in range
        latest = await self.metrics_repository.findLatest()
        if latest:
            return latest
        
        # Fallback: Generate current metrics
        return DashboardMetrics(
            metricsId=f"metrics_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            timestamp=datetime.now(),
            activeUsers=1500,
            totalTransactions=6500,
            fraudAlertsCount=len([a for a in self._dummy_fraud_alerts if not a.isResolved]),
            loanApplicationsCount=50,
            systemHealth="HEALTHY"
        )

    async def getUserActivity(self, userId: str, dateRange: Optional[DateRange] = None) -> List[ActivityLog]:
        """Returns a List<ActivityLog> for a specific user within a date range."""
        return await self.activity_log_repository.findByUserId(userId, dateRange)

    async def generateReport(self, reportType: str, parameters: Dict[str, Any]) -> ReportResponse:
        """
        Generates a Report based on report type and parameters.
        """
        report_id = f"report_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Generate different report types
        if reportType == "user_activity":
            date_range = parameters.get("dateRange")
            user_id = parameters.get("userId")
            if user_id:
                logs = await self.getUserActivity(user_id, date_range)
                data = {
                    "userId": user_id,
                    "totalActivities": len(logs),
                    "activities": [log.model_dump() for log in logs]
                }
            else:
                logs = await self.activity_log_repository.findAll(date_range)
                data = {
                    "totalActivities": len(logs),
                    "activities": [log.model_dump() for log in logs]
                }
        
        elif reportType == "fraud_summary":
            date_range = parameters.get("dateRange")
            filtered_alerts = self._dummy_fraud_alerts
            if date_range:
                filtered_alerts = [
                    alert for alert in filtered_alerts
                    if date_range.startDate <= alert.timestamp <= date_range.endDate
                ]
            data = {
                "totalAlerts": len(filtered_alerts),
                "resolvedAlerts": len([a for a in filtered_alerts if a.isResolved]),
                "unresolvedAlerts": len([a for a in filtered_alerts if not a.isResolved]),
                "alertsBySeverity": {
                    "LOW": len([a for a in filtered_alerts if a.severity.value == "LOW"]),
                    "MEDIUM": len([a for a in filtered_alerts if a.severity.value == "MEDIUM"]),
                    "HIGH": len([a for a in filtered_alerts if a.severity.value == "HIGH"]),
                    "CRITICAL": len([a for a in filtered_alerts if a.severity.value == "CRITICAL"]),
                },
                "alerts": [alert.model_dump() for alert in filtered_alerts]
            }
        
        elif reportType == "system_metrics":
            date_range = parameters.get("dateRange")
            if date_range:
                metrics_list = await self.metrics_repository.findByDateRange(date_range)
            else:
                latest = await self.metrics_repository.findLatest()
                metrics_list = [latest] if latest else []
            
            data = {
                "metrics": [m.model_dump() for m in metrics_list],
                "summary": {
                    "avgActiveUsers": sum(m.activeUsers for m in metrics_list) / len(metrics_list) if metrics_list else 0,
                    "totalTransactions": sum(m.totalTransactions for m in metrics_list),
                    "totalFraudAlerts": sum(m.fraudAlertsCount for m in metrics_list),
                    "totalLoanApplications": sum(m.loanApplicationsCount for m in metrics_list),
                }
            }
        
        else:
            data = {
                "message": f"Report type '{reportType}' not implemented",
                "availableTypes": ["user_activity", "fraud_summary", "system_metrics"]
            }
        
        return ReportResponse(
            reportId=report_id,
            reportType=reportType,
            generatedAt=datetime.now(),
            data=data,
            format=parameters.get("format", "json")
        )

    async def getFraudAlerts(self, dateRange: Optional[DateRange] = None) -> List[FraudAlert]:
        """Returns a List<FraudAlert> for a specified date range."""
        if dateRange:
            return [
                alert for alert in self._dummy_fraud_alerts
                if dateRange.startDate <= alert.timestamp <= dateRange.endDate
            ]
        return self._dummy_fraud_alerts

