from fastapi import Depends, HTTPException, status
from typing import List, Optional
from decimal import Decimal

from ..schemas.dashboard_schema import DashboardMetrics, DashboardResponse, EmployeeTasksResponse, TaskItem
from ..schemas.account_schema import AccountResponse
from ..schemas.transaction_schema import TransactionResponse

from ..repository.loan_repository import LoanRepository
from ..repository.account_repository import AccountRepository
from ..repository.transaction_repository import TransactionRepository
from ..repository.user_repository import UserRepository

from sqlalchemy import select
from app.models.cheque_model import ChequeRequest
from app.enums.cheque_enum import ChequeStatus

from sqlalchemy.ext.asyncio import AsyncSession

from ..enums.loan_enum import LoanStatus

from datetime import date, timedelta, timezone, datetime

import random

class DashboardService:
    """
    Orchestrates calls to multiple repositories to build the Customer Dashboard data.
    """
    def __init__(
        self, 
        account_repo: AccountRepository,
        transaction_repo: TransactionRepository,
        loan_repo: LoanRepository,
        user_repo: UserRepository
    ):
        self.account_repo = account_repo
        self.transaction_repo = transaction_repo
        self.loan_repo = loan_repo
        self.user_repo = user_repo

    async def get_customer_dashboard_data(self, user_id: int) -> DashboardResponse:
        
        # --- 1. Fetch Core Data ---
        
        # All Accounts
        accounts = await self.account_repo.findByUser(user_id)
        
        # Recent Transactions (Limit to 5 for the dashboard list)
        three_days_ago = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=10)
        recent_transactions = await self.transaction_repo.findByUserId(user_id, 
            limit=5000,
            start_date=three_days_ago)
        
        # Loan Applications (To count pending status)
        all_loans = await self.loan_repo.findByUserId(user_id)

        # --- 2. Calculate Metrics ---
        
        # Current Balance (Sum all account balances)
        current_balance = sum(acc.balance for acc in accounts)
        
        # Pending Loans Count
        pending_loans_count = sum(
            1 for loan in all_loans if loan.status == LoanStatus.SUBMITTED or loan.status == LoanStatus.UNDER_REVIEW
        )
        
        # Reward Points (MOCK: Since we don't have a Reward model)
        reward_points = random.randint(300, 600)

        # Identify the primary account for the main card display
        primary_account = accounts[0] if accounts else None
        
        # --- 3. Construct Response ---
        
        metrics = DashboardMetrics(
            currentBalance=current_balance,
            pendingLoansCount=pending_loans_count,
            recentTransactionsCount=len(recent_transactions),
            rewardPoints=reward_points
        )
        user = await self.user_repo.findById(user_id)
        return DashboardResponse(
            name = user.username,
            metrics=metrics,
            # Use TransactionResponse schema for the list display
            recentTransactions=[TransactionResponse.model_validate(tx) for tx in recent_transactions],
            primaryAccount=AccountResponse.model_validate(primary_account) if primary_account else None
        )
    
    async def get_employee_tasks_data(self, db: AsyncSession) -> EmployeeTasksResponse:

        all_loans = await self.loan_repo.get_all_loans()
        pending_loans_count = sum(
            1 for loan in all_loans if loan.status == LoanStatus.SUBMITTED or loan.status == LoanStatus.UNDER_REVIEW
        )
        pending_cheques = await db.execute(select(ChequeRequest).filter(ChequeRequest.status == ChequeStatus.PENDING))
        pending_cheque_count =  len(pending_cheques.scalars().all())
        today_tasks_list = []

        # Task 1: Cheque Validation (from ChequeRequest model data)
        if pending_cheque_count > 0:
            today_tasks_list.append(
                TaskItem(
                    task_id="T001",
                    title="Validate Uploaded Cheques",
                    # Description uses the dynamic count
                    description=f"{pending_cheque_count} cheques pending final review", 
                    count=pending_cheque_count,
                    priority="High"
                )
            )

        # Task 2: Loan Disbursement (from LoanApplication model data)
        if pending_loans_count > 0:
            today_tasks_list.append(
                TaskItem(
                    task_id="T002",
                    title="Process Loan Disbursements",
                    # Description uses the dynamic count
                    description=f"{pending_loans_count} approved loans ready for disbursement", 
                    count=pending_loans_count,
                    priority="Medium"
                )
            )

        # Task 3: Check Cash Flow Reports (Static recurring task, can also be dynamic)
        today_tasks_list.append(
            TaskItem(
                task_id="T003",
                title="Check Cash Flow Reports",
                description="Daily cash flow analysis",
                count=1,
                priority="Low"
            )
        )
        
        # Sort tasks by priority (or time) for display
        # (Simplified sorting for demonstration)
        
        # The function returns the Pydantic model object
        return EmployeeTasksResponse(
            tasks=today_tasks_list
        )
