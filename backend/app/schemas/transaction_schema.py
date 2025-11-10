from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from decimal import Decimal

from ..enums.transaction_enum import TransactionType

# --- Base Schema ---
class TransactionBase(BaseModel):
    amount: Decimal = Field(..., gt=0, decimal_places=2, description="Amount must be positive.")
    description: str = Field(..., max_length=255)
    category: str # e.g., 'Groceries', 'Salary', 'Rent'

# --- Creation Schema: Transfer Funds (Source to Target) ---
class TransactionCreate(TransactionBase):
    sourceAccountId: int = Field(..., description="The account funds will be debited from.")
    targetAccountId: int = Field(..., description="The account funds will be credited to.")

# --- Creation Schema: Deposit/Withdrawal (Single Account) ---
class AccountAdjustment(TransactionBase):
    sourceAccountId: int = Field(..., description="The account being affected (credited/debited).")
    type: TransactionType = Field(..., description="Must be CREDIT or DEBIT.")

# --- Response Schema ---
class TransactionResponse(TransactionBase):
    transactionId: int
    userId: int
    sourceAccountId: int
    targetAccountId: Optional[int] = None
    type: TransactionType
    timestamp: datetime
    
    class Config:
        from_attributes = True
        json_encoders = {
            Decimal: lambda v: str(v)
        }