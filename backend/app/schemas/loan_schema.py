from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from decimal import Decimal

from ..enums.loan_enum import LoanType, LoanStatus

# C: LoanEligibility
class LoanEligibility(BaseModel):
    """Corresponds to the 'LoanEligibility' entity in the UML."""
    userId: int
    isEligible: bool = Field(..., description="Calculated eligibility (True/False).")
    maxLoanAmount: Decimal = Field(..., description="Maximum loan amount user qualifies for.")
    recommendedTenure: int
    interestRate: float
    conditions: List[str] = Field(default_factory=list) # List<String>

# --- Base Schemas ---
class LoanApplicationBase(BaseModel):
    loanType: LoanType
    requestedAmount: Decimal = Field(..., gt=0, decimal_places=2)
    tenure: int = Field(..., gt=0)
    purpose: str = Field(..., max_length=500)

class LoanApplicationCreate(LoanApplicationBase):
    pass # No extra fields needed for creation (userId is from token)

class LoanApplicationUpdate(BaseModel):
    # Only status can be updated via a dedicated endpoint, other fields usually immutable after submission
    status: Optional[LoanStatus] = None
    riskScore: Optional[float] = None
    processedAt: Optional[datetime] = None

# --- Response Schema ---
class LoanApplicationResponse(LoanApplicationBase):
    applicationId: int
    userId: int
    status: LoanStatus
    appliedAt: datetime
    processedAt: Optional[datetime] = None
    riskScore: Optional[float] = None

    class Config:
        from_attributes = True
        json_encoders = {
            Decimal: lambda v: str(v)
        }