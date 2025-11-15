from fastapi import HTTPException, status
from typing import List
from datetime import datetime, timezone
from decimal import Decimal

from ..repository.loan_repository import LoanRepository
from ..models.loan_model import LoanApplication
from ..schemas.loan_schema import LoanApplicationCreate, LoanApplicationResponse, LoanEligibility
from ..enums.loan_enum import LoanType, LoanStatus
from .activity_log_service import ActivityLogService
import random

# Placeholder Services for Eligibility and Risk (AI Guy's responsibility)
# We mock these for now to make the LoanService functional.

class LoanEligibilityService:
    """C: LoanEligibilityService (MOCK) - Calculates eligibility and terms."""
    async def checkEligibility(self, user_id: int, loan_type: LoanType, requested_amount: Decimal) -> LoanEligibility:
        # MOCK IMPLEMENTATION: Assume eligible if amount is under 1,00,000
        is_eligible = requested_amount <= Decimal(100000)
        
        return LoanEligibility(
            userId=user_id,
            isEligible=is_eligible,
            maxLoanAmount=Decimal(150000),
            recommendedTenure=60,
            interestRate=9.5 if is_eligible else 12.0,
            conditions=["Credit score > 700", "Stable income verified"]
        )

class RiskScoringService:
    """C: RiskScoringService (MOCK) - Calculates risk score."""
    async def calculateRiskScore(self, application: LoanApplication) -> float:
        # MOCK IMPLEMENTATION: Random score based on amount
        if application.requestedAmount > Decimal(50000):
            return 0.75 + random.random() * 0.1 # High risk
        return 0.20 + random.random() * 0.1 # Low risk

# --- C: LoanService ---
class LoanService:
    def __init__(
        self, 
        loan_repo: LoanRepository, 
        eligibility_service: LoanEligibilityService, 
        risk_scoring_service: RiskScoringService,
        activity_log_service: ActivityLogService
    ):
        self.loan_repo = loan_repo
        self.eligibility_service = eligibility_service
        self.risk_scoring_service = risk_scoring_service
        self.activity_log_service = activity_log_service

    # applyForLoan(loanData: Map): LoanApplication
    async def applyForLoan(self, loan_data: LoanApplicationCreate, user_id: int) -> LoanApplication:
        # 1. Check eligibility first (Frontend needs this, but we run it on submission too)
        eligibility = await self.eligibility_service.checkEligibility(
            user_id, loan_data.loanType, loan_data.requestedAmount
        )
        if not eligibility.isEligible:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Loan eligibility check failed.")

        # 2. Create the application (Submitted status)
        new_loan = LoanApplication(
            userId=user_id,
            loanType=loan_data.loanType,
            requestedAmount=loan_data.requestedAmount,
            tenure=loan_data.tenure,
            purpose=loan_data.purpose,
            status=LoanStatus.SUBMITTED # Directly submitted
        )
        submitted_loan = await self.loan_repo.saveApplication(new_loan)
        await self.activity_log_service.log_activity(
            user_id=user_id,
            action="Loan Submitted",
            resource_type="LOAN",
            resource_id=str(submitted_loan.applicationId),
            meta_data={"amount": str(submitted_loan.requestedAmount)}
        )
        # ---------------------------------------
        
        return submitted_loan

    # getLoanStatus(applicationId): LoanStatus
    async def getLoanStatus(self, application_id: int, user_id: int) -> LoanApplication:
        loan = await self.loan_repo.findById(application_id)
        if not loan or loan.userId != user_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan application not found or unauthorized.")
        return loan

    # checkEligibility(userId, loanType, amount): LoanEligibility
    async def checkEligibility(self, user_id: int, loan_type: LoanType, amount: Decimal) -> LoanEligibility:
        """API for frontend to check eligibility before submission."""
        return await self.eligibility_service.checkEligibility(user_id, loan_type, amount)
    
    # processLoanApplication(applicationId): void (Admin/Employee feature)
    async def processLoanApplication(self, application_id: int) -> LoanApplication:
        loan = await self.loan_repo.findById(application_id)
        print("----------------------------------", loan.status)
        if (not loan) or (loan.status not in [LoanStatus.SUBMITTED, LoanStatus.UNDER_REVIEW]):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Application not found or already processed.")
            
        # 1. Calculate Risk Score
        risk_score = await self.risk_scoring_service.calculateRiskScore(loan)
        loan.riskScore = risk_score
        
        # 2. Set Status (Simple automatic approval if score is low)
        if risk_score < 0.60:
            loan.status = LoanStatus.APPROVED
            st = "Approved"
        else:
            loan.status = LoanStatus.UNDER_REVIEW # Requires manual review
            st = "Under Review"

        loan.processedAt = datetime.now(timezone.utc).replace(tzinfo=None)
        new_status = loan.status
        processed_loan = await self.loan_repo.saveApplication(loan)
        await self.activity_log_service.log_activity(
            user_id=processed_loan.userId, # Logged under the user whose loan was affected
            action=f"Loan {st} by admin", # e.g., LOAN_APPROVED_BY_ADMIN
            resource_type="LOAN",
            resource_id=str(processed_loan.applicationId),
            meta_data={"status": new_status.value, "risk_score": processed_loan.riskScore}
        )
        # ---------------------------------------------
        
        return processed_loan
        
    # findByUserId(userId): List<LoanApplication>
    async def getLoansByUserId(self, user_id: int) -> List[LoanApplication]:
        """Supports the 'Recent Loan Applications' section on the dashboard."""
        return await self.loan_repo.findByUserId(user_id)