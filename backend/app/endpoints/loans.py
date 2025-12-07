from fastapi import APIRouter, Depends, status
from typing import List, Optional
from decimal import Decimal

from ..schemas import loan_schema
from ..models.user_model import User
from ..dependencies import get_loan_service
from ..services.loan_service import LoanService
from .users import get_current_user # Re-use the authentication dependency
from ..enums.loan_enum import LoanType

router = APIRouter(
    prefix="/loans",
    tags=["Loan Management"],
    dependencies=[Depends(get_current_user)] # All endpoints require auth
)

# --- 1. POST: Submit New Loan Application ---
@router.post("/", response_model=loan_schema.LoanApplicationResponse, status_code=status.HTTP_201_CREATED)
async def submit_loan_application(
    loan_data: loan_schema.LoanApplicationCreate,
    loan_service: LoanService = Depends(get_loan_service),
    current_user: User = Depends(get_current_user)
):
    """(C: LoanService.applyForLoan) Submits a new loan application after eligibility check."""
    return await loan_service.applyForLoan(loan_data, current_user.userId)

# --- 2. GET: Check Eligibility (Frontend Helper) ---
@router.get("/eligibility", response_model=loan_schema.LoanEligibility)
async def check_loan_eligibility(
    loan_type: LoanType,
    amount: Decimal,
    loan_service: LoanService = Depends(get_loan_service),
    current_user: User = Depends(get_current_user)
):
    """(C: LoanService.checkEligibility) Checks user's eligibility and offers terms before submission."""
    return await loan_service.checkEligibility(current_user.userId, loan_type, amount)

# --- 3. GET: Fetch Recent Loan Applications (Dashboard/History) ---
@router.get("/me", response_model=List[loan_schema.LoanApplicationResponse])
async def get_my_loan_history(
    loan_service: LoanService = Depends(get_loan_service),
    current_user: User = Depends(get_current_user)
):
    """(C: LoanService.findByUserId) Retrieves all loan applications for the authenticated user."""
    return await loan_service.getLoansByUserId(current_user.userId)

# --- 3.1. GET: Fetch All Loan Applications (Employee/Admin) ---
@router.get("/all", response_model=List[loan_schema.LoanApplicationResponse])
async def get_all_loans(
    status: Optional[loan_schema.LoanStatus] = None,
    loan_service: LoanService = Depends(get_loan_service),
    current_user: User = Depends(get_current_user)
):
    """(C: LoanService.getAllLoans) Retrieves all loan applications, optionally filtered by status."""
    # NOTE: Add role check here if needed
    return await loan_service.getAllLoans(status)

# --- 4. GET: Get Single Loan Status ---
@router.get("/{application_id}", response_model=loan_schema.LoanApplicationResponse)
async def get_single_loan_status(
    application_id: int,
    loan_service: LoanService = Depends(get_loan_service),
    current_user: User = Depends(get_current_user)
):
    """(C: LoanService.getLoanStatus) Retrieves the status and details of a single application."""
    return await loan_service.getLoanStatus(application_id, current_user.userId)

# --- 5. PATCH: Process Loan (Employee/Admin Endpoint) ---
@router.patch("/{application_id}/process", response_model=loan_schema.LoanApplicationResponse)
async def process_loan_application(
    application_id: int,
    loan_service: LoanService = Depends(get_loan_service),
    current_user: User = Depends(get_current_user)
):
    """(C: LoanService.processLoanApplication) Calculates risk score and updates status (Admin/Employee only)."""
    # NOTE: Authorization check (e.g., if current_user.role != ADMIN) is required here!
    return await loan_service.processLoanApplication(application_id)


@router.patch("/{application_id}/status", response_model=loan_schema.LoanApplicationResponse)
async def update_loan_status(
    application_id: int,
    status_update: loan_schema.LoanApplicationUpdate,
    loan_service: LoanService = Depends(get_loan_service),
    current_user: User = Depends(get_current_user)
):
    """Updates the status of a loan application (Manual Review)."""
    # NOTE: Add role check here if needed (e.g. Employee/Admin only)
    if not status_update.status:
         # If for some reason status is not passed
         raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Status is required")
         
    return await loan_service.process_by_employee(application_id, status_update.status)