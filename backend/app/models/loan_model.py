from sqlalchemy import String, Enum as SQLEnum, ForeignKey, Numeric, DateTime, Float, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from decimal import Decimal
from typing import Optional

from ..database import Base
from ..enums.loan_enum import LoanType, LoanStatus
from .user_model import User # Import User for the relationship
from datetime import timezone


def naive_utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


# C: LoanApplication
class LoanApplication(Base):
    __tablename__ = "loan_applications"

    # UML Fields: 
    applicationId: Mapped[int] = mapped_column("id", primary_key=True)
    userId: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True) 
    
    loanType: Mapped[LoanType] = mapped_column(SQLEnum(LoanType))
    requestedAmount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    tenure: Mapped[int] = mapped_column() # Tenure: Integer (e.g., months or years)
    purpose: Mapped[str] = mapped_column(Text)
    
    status: Mapped[LoanStatus] = mapped_column(SQLEnum(LoanStatus), default=LoanStatus.DRAFT)
    
    appliedAt: Mapped[datetime] = mapped_column("created_at", DateTime, default=naive_utcnow)
    processedAt: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # AI/Risk Fields
    riskScore: Mapped[Optional[float]] = mapped_column(Float, nullable=True) # Matches riskScore: Float
    
    # Relationships
    user: Mapped["User"] = relationship(User, backref="loan_applications")

    def __repr__(self) -> str:
        return f"<LoanApplication(id={self.applicationId}, user={self.userId}, status='{self.status}')>"