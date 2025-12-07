from sqlalchemy import Column, Integer, String, Float, Enum as SQLEnum, DateTime, ForeignKey, JSON
from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from app.database import Base
from app.enums.cheque_enum import ChequeStatus

def naive_utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)

class ChequeRequest(Base):
    __tablename__ = "cheque_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    account_number: Mapped[str] = mapped_column(String, nullable=False)
    cheque_image_base64: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[ChequeStatus] = mapped_column(SQLEnum(ChequeStatus), default=ChequeStatus.PENDING)
    automated_validation_result: Mapped[dict] = mapped_column(JSON, nullable=True)
    employee_message: Mapped[Optional[str]] = mapped_column(String, nullable=True)  # Message from employee (approval/rejection note)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=naive_utcnow)

    # Relationship to User
    user = relationship("User", backref="cheque_requests")

    def __repr__(self) -> str:
        return f"<ChequeRequest(id={self.id}, user_id={self.user_id}, status='{self.status}')>"