from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from ..schemas import account_schema
from ..models.user_model import User
from ..dependencies import get_account_service
from ..services.account_service import AccountService
from .users import get_current_user # Re-use the authentication dependency

router = APIRouter(
    prefix="/accounts",
    tags=["Accounts"],
    dependencies=[Depends(get_current_user)] # All endpoints require auth
)

# --- 1. Create Account (Employee/Admin Functionality) ---
@router.post("/", response_model=account_schema.AccountResponse, status_code=status.HTTP_201_CREATED)
async def create_account(
    account_data: account_schema.AccountCreate,
    account_service: AccountService = Depends(get_account_service),
    current_user: User = Depends(get_current_user)
):
    # Simplified auth check: Only Admins or Employees can create accounts for other users
    if current_user.role not in ["ADMIN", "EMPLOYEE", "BRANCH_OFFICER"]:
        # Customer can only create an account for themselves (or we can block them entirely)
        if account_data.userId != current_user.userId:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to create account for this user")
            
    return await account_service.createAccount(account_data)

# --- 2. Get All Accounts for Current User (Dashboard Requirement) ---
@router.get("/me", response_model=List[account_schema.AccountResponse])
async def read_my_accounts(
    account_service: AccountService = Depends(get_account_service),
    current_user: User = Depends(get_current_user)
):
    """Retrieves all accounts owned by the currently authenticated user."""
    return await account_service.getAccountsByUserId(current_user.userId)

# --- 3. Get Single Account by ID ---
@router.get("/{account_id}", response_model=account_schema.AccountResponse)
async def read_single_account(
    account_id: int,
    account_service: AccountService = Depends(get_account_service),
    current_user: User = Depends(get_current_user)
):
    """Retrieves a single account, verifies ownership."""
    # The service layer handles both finding the account and verifying ownership
    return await account_service.getAccountByIdAndVerifyOwner(account_id, current_user.userId)