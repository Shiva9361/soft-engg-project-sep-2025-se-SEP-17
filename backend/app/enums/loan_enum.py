from enum import Enum

class LoanType(str, Enum):
    """Corresponds to the 'LoanType' enum (B) in the UML."""
    PERSONAL = "PERSONAL"
    HOME = "HOME"
    VEHICLE = "VEHICLE"
    EDUCATION = "EDUCATION"
    BUSINESS = "BUSINESS"

class LoanStatus(str, Enum):
    """Corresponds to the 'LoanStatus' enum (E) in the UML."""
    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    UNDER_REVIEW = "UNDER_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    DISBURSED = "DISBURSED"