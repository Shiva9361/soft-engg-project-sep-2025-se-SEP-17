from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from sqlalchemy.future import select
from ..models import account_model
from ..schemas import account_schema
import random
import string

class AccountRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # Helper function to generate unique account number
    def _generate_account_number(self) -> str:
        return ''.join(random.choices(string.digits, k=10))

    # findById
    async def findById(self, account_id: int) -> Optional[account_model.Account]:
        result = await self.db.execute(
            select(account_model.Account).filter(account_model.Account.accountId == account_id)
        )
        return result.scalar_one_or_none()

    # findByUser
    async def findByUser(self, user_id: int) -> List[account_model.Account]:
        result = await self.db.execute(
            select(account_model.Account).filter(account_model.Account.userId == user_id)
        )
        return result.scalars().all()

    # save
    async def save(self, account: account_model.Account) -> account_model.Account:
        self.db.add(account)
        await self.db.commit()
        await self.db.refresh(account)
        return account

    # create (Includes account number generation)
    async def create(self, account_data: account_schema.AccountCreate) -> account_model.Account:
        # Generate a unique 10-digit account number (collision check is omitted for brevity)
        new_account_number = self._generate_account_number() 
        
        db_account = account_model.Account(
            userId=account_data.userId,
            accountType=account_data.accountType,
            accountNumber=new_account_number,
            balance=0.00 # Always start at zero
        )
        return await self.save(db_account)
    
    async def update(self, data: account_schema.AccountUpdate):
        result = await self.db.execute(
            select(account_model.Account).filter(account_model.Account.userId == data.user_id)
        )
        acc = result.scalar_one_or_none()
        if acc:
            print("-----------------------yes here")
            acc.balance += data.balance
            await self.db.commit()
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Account not found")