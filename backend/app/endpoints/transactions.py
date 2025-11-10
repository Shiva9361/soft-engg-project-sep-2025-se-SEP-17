from fastapi import APIRouter, Depends, status
from typing import List

from ..schemas import transaction_schema
from ..models.user_model import User
from ..dependencies import get_transaction_service
from ..services.transaction_service import TransactionService
from .users import get_current_user # Re-use the authentication dependency

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
    dependencies=[Depends(get_current_user)] # All endpoints require auth
)

# --- 1. POST: Transfer Funds (Core Banking Logic) ---
@router.post(
    "/transfer", 
    response_model=transaction_schema.TransactionResponse, 
    status_code=status.HTTP_200_OK
)
async def transfer_funds(
    transfer_data: transaction_schema.TransactionCreate,
    transaction_service: TransactionService = Depends(get_transaction_service),
    current_user: User = Depends(get_current_user)
):
    """
    Executes an atomic transfer from sourceAccountId to targetAccountId.
    Requires user to own the source account.
    """
    return await transaction_service.transfer_funds(transfer_data, current_user.userId)


# --- 2. POST: Deposit/Withdrawal (Adjust Single Account) ---
@router.post(
    "/adjust", 
    response_model=transaction_schema.TransactionResponse, 
    status_code=status.HTTP_200_OK
)
async def adjust_balance(
    adjustment_data: transaction_schema.AccountAdjustment,
    transaction_service: TransactionService = Depends(get_transaction_service),
    current_user: User = Depends(get_current_user)
):
    """
    Handles single account adjustments (Deposits/Withdrawals).
    The user must own the account being adjusted.
    """
    # Note: Only CREDIT and DEBIT types are allowed by the service for this endpoint
    return await transaction_service.adjust_account_balance(adjustment_data, current_user.userId)


# --- 3. GET: Fetch My Transaction History (Dashboard Requirement) ---
@router.get(
    "/me", 
    response_model=List[transaction_schema.TransactionResponse]
)
async def get_my_transactions(
    limit: int = 10, # Limit the number of transactions for performance
    transaction_service: TransactionService = Depends(get_transaction_service),
    current_user: User = Depends(get_current_user)
):
    """Retrieves recent transactions initiated by the current user."""
    return await transaction_service.get_user_transactions(current_user.userId, limit=limit)