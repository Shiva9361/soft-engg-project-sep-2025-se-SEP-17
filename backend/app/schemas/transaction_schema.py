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
    sourceAccountId: Optional[int] = Field(None, description="The account funds will be debited from.")
    targetAccountId: Optional[int] = Field(None, description="The account funds will be credited to.")

# --- Creation Schema: Deposit/Withdrawal (Single Account) ---
class AccountAdjustment(TransactionBase):
    sourceAccountId: Optional[int] = Field(None, description="The account being affected (credited/debited).")
    type: TransactionType = Field(..., description="Must be CREDIT or DEBIT.")

# --- Response Schema ---
class TransactionResponse(TransactionBase):
    transactionId: int
    userId: int
    sourceAccountId: Optional[int] = Field(None)
    targetAccountId: Optional[int] = None
    type: TransactionType
    timestamp: datetime
    
    class Config:
        from_attributes = True
        json_encoders = {
            Decimal: lambda v: str(v)
        }