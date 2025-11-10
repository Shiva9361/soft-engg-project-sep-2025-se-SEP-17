from sqlalchemy import Column, Integer, String, Enum as SQLEnum, ForeignKey, Numeric, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from decimal import Decimal
from typing import Optional

from ..database import Base
from ..enums.transaction_enum import TransactionType
from ..models.account_model import Account # Import Account model

# C: Transaction
class Transaction(Base):
    __tablename__ = "transactions"

    # UML Fields: transactionId, userId, accountId (adapted), amount, type, category, timestamp, description
    transactionId: Mapped[int] = mapped_column("id", primary_key=True)
    userId: Mapped[int] = mapped_column(ForeignKey("users.id")) # User who initiated the transaction
    
    # Financial Linkage: Adapted for dual-account tracking (Crucial for transfers)
    # 1. The account money is coming FROM (required for all types)
    sourceAccountId: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=True) 
    
    # 2. The account money is going TO (nullable for deposit/withdrawal)
    targetAccountId: Mapped[Optional[int]] = mapped_column(ForeignKey("accounts.id"), nullable=True) 
    
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2)) # Amount is always positive
    
    type: Mapped[TransactionType] = mapped_column(SQLEnum(TransactionType))
    category: Mapped[str] = mapped_column(String) # Will store a general category string (e.g., 'ATM Withdrawal', 'Salary Credit')
    
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    description: Mapped[str] = mapped_column(Text, default="")

    # Relationships (for ORM access)
    source_account: Mapped["Account"] = relationship(
        Account, foreign_keys=[sourceAccountId], backref="source_transactions"
    )
    target_account: Mapped[Optional["Account"]] = relationship(
        Account, foreign_keys=[targetAccountId], backref="target_transactions"
    )
    # The 'owner' relationship to User is handled by the userId ForeignKey
    
    def __repr__(self) -> str:
        return f"<Transaction(id={self.transactionId}, type='{self.type}', amount={self.amount})>"