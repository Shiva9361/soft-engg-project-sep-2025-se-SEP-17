from sqlalchemy import Column, Integer, Date, ForeignKey, String, Enum, DateTime
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.database import Base
import enum
from datetime import date, datetime, timezone

from ..database import Base

def naive_utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)

class LeaveRequest(Base):
    __tablename__ = "leave_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    
    # Employee who is requesting the leave
    employee_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    
    reason: Mapped[str] = mapped_column(String(255), nullable=True)
    
    requested_at: Mapped[datetime] = mapped_column(DateTime, default=naive_utcnow)

    # Relationships
    employee = relationship("User", backref="leave_requests")

    def __repr__(self) -> str:
        return f"<LeaveRequest(id={self.id}, employee_id={self.employee_id}, status='{self.status}')>"