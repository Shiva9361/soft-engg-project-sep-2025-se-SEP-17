from typing import List, Optional
from datetime import datetime
from ..models.admin_model import ActivityLog
from ..schemas.admin_schema import DateRange

class ActivityLogRepository:
    """Implements the ActivityLogRepository interface for activity log operations with dummy data."""

    def __init__(self):
        # Dummy data storage
        self._dummy_logs: List[ActivityLog] = self._generate_dummy_logs()

    def _generate_dummy_logs(self) -> List[ActivityLog]:
        """Generate dummy activity logs."""
        base_time = datetime.now()
        return [
            ActivityLog(
                logId="log_001",
                userId="user_1",
                action="login",
                resourceType="user",
                resourceId="user_1",
                timestamp=base_time.replace(hour=9, minute=15),
                ipAddress="192.168.1.100",
                metadata={"device": "Chrome", "location": "New York"}
            ),
            ActivityLog(
                logId="log_002",
                userId="user_1",
                action="transfer",
                resourceType="account",
                resourceId="acc_123",
                timestamp=base_time.replace(hour=9, minute=30),
                ipAddress="192.168.1.100",
                metadata={"amount": 500.00, "recipient": "acc_456"}
            ),
            ActivityLog(
                logId="log_003",
                userId="user_2",
                action="login",
                resourceType="user",
                resourceId="user_2",
                timestamp=base_time.replace(hour=10, minute=0),
                ipAddress="192.168.1.101",
                metadata={"device": "Firefox", "location": "Los Angeles"}
            ),
            ActivityLog(
                logId="log_004",
                userId="user_2",
                action="loan_application",
                resourceType="loan",
                resourceId="loan_789",
                timestamp=base_time.replace(hour=10, minute=45),
                ipAddress="192.168.1.101",
                metadata={"amount": 10000.00, "status": "pending"}
            ),
            ActivityLog(
                logId="log_005",
                userId="user_3",
                action="account_creation",
                resourceType="account",
                resourceId="acc_789",
                timestamp=base_time.replace(hour=11, minute=20),
                ipAddress="192.168.1.102",
                metadata={"accountType": "savings"}
            ),
            ActivityLog(
                logId="log_006",
                userId="user_1",
                action="logout",
                resourceType="user",
                resourceId="user_1",
                timestamp=base_time.replace(hour=12, minute=0),
                ipAddress="192.168.1.100",
                metadata={}
            ),
            ActivityLog(
                logId="log_007",
                userId="user_4",
                action="transfer",
                resourceType="account",
                resourceId="acc_321",
                timestamp=base_time.replace(hour=13, minute=15),
                ipAddress="192.168.1.103",
                metadata={"amount": 1500.00, "recipient": "acc_654"}
            ),
            ActivityLog(
                logId="log_008",
                userId="user_2",
                action="password_change",
                resourceType="user",
                resourceId="user_2",
                timestamp=base_time.replace(hour=14, minute=30),
                ipAddress="192.168.1.101",
                metadata={"method": "self_service"}
            ),
        ]

    async def save(self, log: ActivityLog) -> ActivityLog:
        """Saves an ActivityLog object and returns the saved object."""
        self._dummy_logs.append(log)
        return log

    async def findByUserId(self, userId: str, dateRange: Optional[DateRange] = None) -> List[ActivityLog]:
        """Retrieves a List<ActivityLog> for a given user and date range."""
        filtered_logs = [log for log in self._dummy_logs if log.userId == userId]
        
        if dateRange:
            filtered_logs = [
                log for log in filtered_logs
                if dateRange.startDate <= log.timestamp <= dateRange.endDate
            ]
        
        return filtered_logs

    async def findAll(self, dateRange: Optional[DateRange] = None) -> List[ActivityLog]:
        """Retrieves all activity logs, optionally filtered by date range."""
        if dateRange:
            return [
                log for log in self._dummy_logs
                if dateRange.startDate <= log.timestamp <= dateRange.endDate
            ]
        return self._dummy_logs

