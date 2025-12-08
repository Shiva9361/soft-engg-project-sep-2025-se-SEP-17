from sqlalchemy import Column, Integer, String, Enum as SQLEnum, ForeignKey, Numeric, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from app.database import Base
from ..enums.account_enum import AccountType, AccountStatus
from .user_model import User # Import the User model

# --- Account Entity (C: Account) ---
class Account(Base):
    __tablename__ = "accounts"

    accountId: Mapped[int] = mapped_column("id", primary_key=True)
    
    # Link to User (Foreign Key)
    userId: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    
    accountNumber: Mapped[str] = mapped_column(String, unique=True, index=True)
    accountType: Mapped[AccountType] = mapped_column(SQLEnum(AccountType))
    status: Mapped[AccountStatus] = mapped_column(SQLEnum(AccountStatus), default=AccountStatus.ACTIVE)
    
    # Financial Fields - Use Numeric for precise decimal storage
    balance: Mapped[float] = mapped_column(Numeric(12, 2), default=0.00)
    
    # Timestamps
    openedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Relationships
    owner: Mapped["User"] = relationship(User, backref="accounts")
    # transactions = relationship("Transaction", back_populates="account") # Link to Transaction model later

    def __repr__(self) -> str:
        return f"<Account(id={self.accountId}, number='{self.accountNumber}', balance={self.balance})>"