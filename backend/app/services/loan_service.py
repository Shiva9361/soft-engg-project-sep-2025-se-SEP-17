from fastapi import HTTPException, status
from typing import List, Optional
from datetime import datetime, timezone
from decimal import Decimal
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field

from ..repository.loan_repository import LoanRepository
from ..repository.user_repository import UserRepository
from ..repository.account_repository import AccountRepository
from ..models.loan_model import LoanApplication
from ..schemas.loan_schema import LoanApplicationCreate, LoanApplicationResponse, LoanEligibility
from ..schemas.account_schema import AccountUpdate, AccountCreate
from ..enums.loan_enum import LoanType, LoanStatus
from ..enums.account_enum import AccountType
from ..config import settings


class LoanEligibilityPydantic(BaseModel):
    is_eligible: bool = Field(description="Whether the user is eligible for the loan")
    max_loan_amount: float = Field(description="Maximum loan amount the user is eligible for")
    recommended_tenure: int = Field(description="Recommended loan tenure in months")
    interest_rate: float = Field(description="Applicable interest rate")
    conditions: List[str] = Field(description="Conditions for the loan")


class RiskScorePydantic(BaseModel):
    risk_score: float = Field(description="The calculated risk score for the loan application, ranging from 0.0 to 1.0")
from .activity_log_service import ActivityLogService
import random


class LoanEligibilityService:
    """Service to determine loan eligibility using GenAI."""

    def __init__(
        self,
        user_repo: UserRepository,
        account_repo: AccountRepository,
        loan_repo: LoanRepository,
        settings: settings,
    ):
        self.user_repo = user_repo
        self.account_repo = account_repo
        self.loan_repo = loan_repo
        self.langchain_chat = ChatGroq(
            temperature=0, groq_api_key=settings.GROQ_API_KEY, model_name="llama-3.1-8b-instant"
        )

    async def checkEligibility(self, user_id: int, loan_type: LoanType, requested_amount: Decimal) -> LoanEligibility:
        user = await self.user_repo.findById(user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        accounts = await self.account_repo.findByUser(user_id)
        loans = await self.loan_repo.findByUserId(user_id)

        accounts_summary = "\n".join(
            [f"- Account {acc.accountId}: Type: {acc.accountType.value}, Balance: {acc.balance}" for acc in accounts]
        )
        loans_summary = "\n".join(
            [f"- Loan {ln.applicationId}: Type: {ln.loanType.value}, Amount: {ln.requestedAmount}, Status: {ln.status.value}" for ln in loans]
        )

        parser = JsonOutputParser(pydantic_object=LoanEligibilityPydantic)
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are an AI assistant that determines loan eligibility based on user data. Provide the response in JSON format.",
                ),
                (
                    "user",
                    "User Details:\n- User ID: {user_id}\n- User Role: {user_role}\n\n"
                    "Financial Summary:\n{accounts_summary}\n\n"
                    "Loan History:\n{loans_summary}\n\n"
                    "Requested Loan:\n- Type: {loan_type}\n- Amount: {requested_amount}\n\n"
                    "Based on this information, is the user eligible for the loan? "
                    "Provide eligibility status, max loan amount, recommended tenure, interest rate, and any conditions.\n\n"
                    "{format_instructions}",
                ),
            ]
        )
        chain = prompt | self.langchain_chat | parser

        try:
            response_data = await chain.ainvoke(
                {
                    "user_id": user_id,
                    "user_role": user.role.value,
                    "accounts_summary": accounts_summary,
                    "loans_summary": loans_summary,
                    "loan_type": loan_type.value,
                    "requested_amount": float(requested_amount),
                    "format_instructions": parser.get_format_instructions(),
                }
            )
            return LoanEligibility(
                userId=user_id,
                isEligible=response_data["is_eligible"],
                maxLoanAmount=Decimal(str(response_data["max_loan_amount"])),
                recommendedTenure=response_data["recommended_tenure"],
                interestRate=response_data["interest_rate"],
                conditions=response_data["conditions"]
            )
        except Exception as e:
            print(f"Error checking loan eligibility with GenAI: {e}")
            # Fallback to a mock implementation
            is_eligible = requested_amount <= Decimal(100000)
            return LoanEligibility(
                userId=user_id,
                isEligible=is_eligible,
                maxLoanAmount=Decimal(150000),
                recommendedTenure=60,
                interestRate=9.5 if is_eligible else 12.0,
                conditions=["Credit score > 700", "Stable income verified"],
            )


class RiskScoringService:
    """Service to calculate risk score for a loan application using GenAI."""

    def __init__(self, settings: settings):
        self.langchain_chat = ChatGroq(
            temperature=0, groq_api_key=settings.GROQ_API_KEY, model_name="llama-3.1-8b-instant"
        )

    async def calculateRiskScore(self, application: LoanApplication) -> float:
        parser = JsonOutputParser(pydantic_object=RiskScorePydantic)
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are an AI assistant that calculates a risk score for a loan application. The score should be between 0.0 (low risk) and 1.0 (high risk). Provide the response in JSON format.",
                ),
                (
                    "user",
                    "Loan Application Details:\n"
                    "- Loan Type: {loan_type}\n"
                    "- Requested Amount: {requested_amount}\n"
                    "- Tenure: {tenure} months\n"
                    "- Purpose: {purpose}\n\n"
                    "Calculate the risk score for this loan application.\n\n"
                    "{format_instructions}",
                ),
            ]
        )
        chain = prompt | self.langchain_chat | parser

        try:
            response_data = await chain.ainvoke(
                {
                    "loan_type": application.loanType.value,
                    "requested_amount": float(application.requestedAmount),
                    "tenure": application.tenure,
                    "purpose": application.purpose,
                    "format_instructions": parser.get_format_instructions(),
                }
            )
            return response_data["risk_score"]
        except Exception as e:
            print(f"Error calculating risk score with GenAI: {e}")
            # Fallback to a mock implementation
            if application.requestedAmount > Decimal(50000):
                return 0.75
            return 0.20


from ..services.transaction_service import TransactionService
from ..schemas.transaction_schema import AccountAdjustment
from ..enums.transaction_enum import TransactionType

# --- C: LoanService ---
class LoanService:
    def __init__(
        self, 
        loan_repo: LoanRepository, 
        account_repo: AccountRepository,
        eligibility_service: LoanEligibilityService, 
        risk_scoring_service: RiskScoringService,
        activity_log_service: ActivityLogService,
        transaction_service: TransactionService
    ):
        self.account_repo = account_repo
        self.loan_repo = loan_repo
        self.eligibility_service = eligibility_service
        self.risk_scoring_service = risk_scoring_service
        self.activity_log_service = activity_log_service
        self.transaction_service = transaction_service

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

        if st == "Approved":
            # Check for account existence, create if missing
            accounts = await self.account_repo.findByUser(processed_loan.userId)
            if not accounts:
                new_acc = AccountCreate(userId=processed_loan.userId, accountType=AccountType.SAVINGS)
                created_acc = await self.account_repo.create(new_acc)
                target_account_id = created_acc.accountId
            else:
                target_account_id = accounts[0].accountId
            
            # Use TransactionService to credit and create record
            adjustment = AccountAdjustment(
                amount=processed_loan.requestedAmount,
                description=f"Loan Disbursement: #{processed_loan.applicationId}",
                category="Loan",
                sourceAccountId=target_account_id,
                type=TransactionType.CREDIT
            )
            await self.transaction_service.adjust_account_balance(adjustment, processed_loan.userId)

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

    # getAllLoans(status): List[LoanApplication]
    async def getAllLoans(self, status: Optional[LoanStatus] = None) -> List[LoanApplication]:
        """Retrieves all loan applications, optionally filtered by status."""
        return await self.loan_repo.get_all_loans(status)
    
    async def process_by_employee(self, application_id: int, new_status: LoanStatus) -> LoanApplication:
        loan = await self.loan_repo.findById(application_id)
        if not loan:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found")
            
        await self.loan_repo.updateStatus(application_id, new_status)
        
        # Refetch to get updated fields (like processedAt) and status
        updated_loan = await self.loan_repo.findById(application_id)
        
        if new_status == LoanStatus.APPROVED:
            # Check for account existence, create if missing
            accounts = await self.account_repo.findByUser(updated_loan.userId)
            if not accounts:
                new_acc = AccountCreate(userId=updated_loan.userId, accountType=AccountType.SAVINGS)
                created_acc = await self.account_repo.create(new_acc)
                target_account_id = created_acc.accountId
            else:
                target_account_id = accounts[0].accountId

            # Use TransactionService to credit and create record
            adjustment = AccountAdjustment(
                amount=updated_loan.requestedAmount,
                description=f"Loan Disbursement: #{updated_loan.applicationId}",
                category="Loan",
                sourceAccountId=target_account_id, 
                type=TransactionType.CREDIT
            )
            await self.transaction_service.adjust_account_balance(adjustment, updated_loan.userId)
            
        return updated_loan