from fastapi import HTTPException, status
from typing import List
from ..repository.account_repository import AccountRepository
from ..repository.user_repository import UserRepository
from ..schemas.account_schema import AccountCreate, AccountUpdate
from ..models.account_model import Account

class AccountService:
    def __init__(self, account_repo: AccountRepository, user_repo: UserRepository):
        self.account_repo = account_repo
        self.user_repo = user_repo

    # Create new account
    async def createAccount(self, account_data: AccountCreate) -> Account:
        # 1. Check if user exists
        user = await self.user_repo.findById(account_data.userId)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        
        # 2. Create and save account
        return await self.account_repo.create(account_data)

    # Get accounts for a user
    async def getAccountsByUserId(self, user_id: int) -> List[Account]:
        return await self.account_repo.findByUser(user_id)

    # Get a single account and check ownership
    async def getAccountByIdAndVerifyOwner(self, account_id: int, user_id: int) -> Account:
        account = await self.account_repo.findById(account_id)
        if not account:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
        
        # Security check: Does the authenticated user own this account?
        if account.userId != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to access this account")
        
        return account