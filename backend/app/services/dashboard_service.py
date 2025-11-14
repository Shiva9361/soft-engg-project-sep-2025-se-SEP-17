from fastapi import Depends, HTTPException, status
from typing import List, Optional
from decimal import Decimal

from ..schemas.dashboard_schema import DashboardMetrics, DashboardResponse
from ..schemas.account_schema import AccountResponse
from ..schemas.transaction_schema import TransactionResponse

from ..repository.loan_repository import LoanRepository
from ..repository.account_repository import AccountRepository
from ..repository.transaction_repository import TransactionRepository
from ..repository.user_repository import UserRepository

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