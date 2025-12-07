from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from decimal import Decimal
from ..enums.account_enum import AccountType, AccountStatus

# --- Base Schemas ---
class AccountBase(BaseModel):
    accountType: AccountType = Field(AccountType.SAVINGS)
    
class AccountCreate(AccountBase):
    # When creating, link it to an existing user
    userId: int
    # Note: accountNumber is typically system-generated, but can be provided here
    
class AccountUpdate(BaseModel):
    status: Optional[AccountStatus] = None
    accountType: Optional[AccountType] = None
    balance: Optional[int] = None
    user_id: Optional[int] = None



# --- Response Schema ---
class AccountResponse(AccountBase):
    accountId: int
    userId: int
    accountNumber: str
    status: AccountStatus
    balance: Decimal # Use Decimal for precision in Python side as well
    openedAt: datetime

    class Config:
        from_attributes = True
        json_encoders = {
            Decimal: lambda v: str(v) # Encode Decimal to string for JSON consistency
        }