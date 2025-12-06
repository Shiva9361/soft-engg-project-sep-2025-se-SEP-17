from pydantic import BaseModel, Field
from decimal import Decimal
from typing import List, Optional
from datetime import datetime

# Import necessary schemas for nesting
from .account_schema import AccountResponse
from .transaction_schema import TransactionResponse
from ..enums.loan_enum import LoanStatus

# --- Dashboard Metric Structure ---
class DashboardMetrics(BaseModel):
    # Account Overview Card (Calculated from Account model)
    currentBalance: Decimal = Field(..., description="Sum of balances across all primary user accounts.")
    
    # Pending Loans Card (Calculated from LoanApplication model)
    pendingLoansCount: int
    
    # Recent Transactions Card (Calculated from Transaction model)
    recentTransactionsCount: int
    
    # Reward Points Card (MOCK: Needs a Reward model, we mock the value)
    rewardPoints: int

# --- Full Dashboard Response ---
class DashboardResponse(BaseModel):
    # Aggregated metrics for the top cards
    name: str
    metrics: DashboardMetrics
    
    # Data for the Recent Transactions List
    recentTransactions: List[TransactionResponse]
    
    # Optional: Primary account details (useful for display)
    primaryAccount: Optional[AccountResponse]


class TaskItem(BaseModel):
    """Represents a single task item for the dashboard view."""
    task_id: str
    title: str
    description: str
    count: int
    priority: str

class EmployeeTasksResponse(BaseModel):
    tasks: List[TaskItem]