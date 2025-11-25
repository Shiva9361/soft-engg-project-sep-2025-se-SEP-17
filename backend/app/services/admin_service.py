# app/services/admin_service.py (FIXED AND INTEGRATED)
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from ..schemas.admin_schema import DashboardMetrics, ActivityLogResponse, DateRange, ReportResponse, DashboardMetricsResponse
# Import all required database repositories
from ..repository.activity_log_repository import ActivityLogRepository
from ..repository.metrics_repository import MetricsRepository # Only used for findLatest mock
from ..repository.user_repository import UserRepository
from ..repository.loan_repository import LoanRepository
from ..repository.transaction_repository import TransactionRepository

from ..enums.loan_enum import LoanStatus
from ..enums.transaction_enum import TransactionType
from ..models.user_model import UserRole
from ..models.admin_model import ActivityLog

from fastapi import status, HTTPException

import random

# We remove the dummy fraud logic and replace it with real metric calculations

class AdminService:
    def __init__(
        self,
        user_repo: UserRepository,
        loan_repo: LoanRepository,
        transaction_repo: TransactionRepository,
        activity_log_repo: ActivityLogRepository, # Use the actual repo instance
        metrics_repo: MetricsRepository # Kept for UML compliance, but unused
    ):
        self.user_repo = user_repo
        self.loan_repo = loan_repo
        self.transaction_repo = transaction_repo
        self.activity_log_repo = activity_log_repo
        self.metrics_repo = metrics_repo
    
    # FIX 1: getDashboardMetrics now calculates metrics dynamically
    async def getDashboardMetrics(self, dateRange: Optional[DateRange] = None) -> DashboardMetrics:
        """Calculates and returns DashboardMetrics dynamically from core repositories."""
        
        # 1. Fetch data required for calculations (we fetch all users/loans/txs for simplicity)
        all_users = await self.user_repo.get_all_users()
        all_loans = await self.loan_repo.get_all_loans()
        
        # We need a method to get ALL transactions in the TransactionRepo
        all_transactions = await self.transaction_repo.get_all_transactions()
        
        # 2. Calculate Metrics to match Admin Dashboard Screen
        total_customers = sum(1 for user in all_users if user.role == UserRole.CUSTOMER)
        
        # Active Loans (Loans that are Approved or Disbursed)
        active_loans = sum(1 for loan in all_loans if loan.status in [LoanStatus.APPROVED, LoanStatus.DISBURSED])
        
        # Total Revenue (Simplistic: Sum of all credit transactions)
        total_revenue = Decimal(sum(
            tx.amount for tx in all_transactions 
            if tx.type == TransactionType.CREDIT
        )).quantize(Decimal('0.01'))
        
        # Total Transactions Count
        total_transactions_count = len(all_transactions)
        
        # MOCKS/Placeholders for missing models
        pending_cheques = random.randint(10, 50) 
        # fraud_alerts_count = random.randint(0, 5) 
        active_users_count = len(all_users) # All users are considered active for this metric

        return DashboardMetricsResponse(
            metricsId=f"metrics_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            timestamp=datetime.now(timezone.utc).replace(tzinfo=None), # Use naive UTC
            totalCustomers=total_customers, # FIX: Added to Pydantic model
            activeUsers=active_users_count,
            totalTransactions=total_transactions_count,
            loanApplicationsCount=len(all_loans),
            systemHealth="OK",
            totalRevenue=total_revenue,
            pendingCheques=pending_cheques,
            active_loans=active_loans
        )

    # FIX 2: getUserActivity uses the actual DB repository
    async def getUserActivity(self, user_id: str, dateRange: Optional[DateRange] = None) -> List[ActivityLog]:
        """Returns a List<ActivityLog> for a specific user within a date range."""
        # Convert str userId to int
        try:
            user_id_int = int(user_id)
        except ValueError:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid user ID format.")
            
        logs = await self.activity_log_repo.findByUserId(user_id_int, dateRange)
        # We need to return the ActivityLog SQLAlchemy model list, not ActivityLog Pydantic model list
        return logs 

    # FIX 3: generateReport uses dynamic metrics and actual DB logging
    async def generateReport(self, reportType: str, parameters: Dict[str, Any]) -> ReportResponse:
        """Generates a structured report based on report type and parameters."""
        report_id = f"report_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        if reportType == "system_metrics":
            metrics = await self.getDashboardMetrics()
            
            data = {
                "metrics": [metrics.model_dump()],
                "summary": {
                    "totalCustomers": metrics.totalCustomers,
                    "active_loans": metrics.active_loans,
                    "totalTransactions": metrics.totalTransactions,
                    "totalRevenue": metrics.totalRevenue,
                }
            }
        
        elif reportType == "user_activity":
            date_range = parameters.get("dateRange")
            logs = await self.activity_log_repo.findAll(date_range)
            pydantic_logs = [ActivityLogResponse.model_validate(log) for log in logs]
        
            data = {
                "totalActivities": len(logs),
                "activities": [log.model_dump() for log in pydantic_logs]
            }
        
        else:
            data = {"message": f"Report type '{reportType}' not implemented"}
        
        return ReportResponse(
            reportId=report_id,
            reportType=reportType,
            generatedAt=datetime.now(timezone.utc).replace(tzinfo=None),
            data=data,
            format=parameters.get("format", "json")
        )