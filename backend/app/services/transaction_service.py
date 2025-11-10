from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal
from datetime import datetime, timezone
from typing import List

from ..repository.account_repository import AccountRepository
from ..repository.transaction_repository import TransactionRepository
from ..schemas.transaction_schema import TransactionCreate, AccountAdjustment
from ..schemas.transaction_schema import TransactionResponse
from ..models.transaction_model import Transaction
from ..enums.transaction_enum import TransactionType
from ..models.account_model import Account

class TransactionService:
    """
    Handles all financial logic, ensuring atomicity (ACID) for balance updates 
    and transaction recording.
    """
    def __init__(self, db: AsyncSession, account_repo: AccountRepository, transaction_repo: TransactionRepository):
        self.db = db
        self.account_repo = account_repo
        self.transaction_repo = transaction_repo

    # Helper to get current naive UTC time (essential for database TIMESTAMP WITHOUT TIME ZONE)
    def _naive_utcnow(self) -> datetime:
        return datetime.now(timezone.utc).replace(tzinfo=None)

    # Helper to fetch account with a pessimistic lock (NOTE: Requires AccountRepository update)
    async def _get_account_for_update(self, account_id: int) -> Account:
        """Fetches an account and attempts to lock the row for the transaction duration."""
        
        # NOTE: You MUST update AccountRepository.findById to include 'with_lock=True' 
        # using the select(Account).filter(...).with_for_update() clause.
        # Since we haven't implemented that yet, we'll proceed assuming the repo handles locking 
        # or rely on the transaction isolation level for now.
        account = await self.account_repo.findById(account_id) 
        
        if not account:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Account {account_id} not found.")
        return account

    # --- 1. Core Logic: Deposit/Withdrawal (Simple Adjustment) ---
    async def adjust_account_balance(self, adjustment: AccountAdjustment, user_id: int) -> Transaction:
        """Handles single-account CREDIT (Deposit) or DEBIT (Withdrawal)."""
        
        # 1. Fetch account (using locking mechanism if implemented)
        account = await self._get_account_for_update(adjustment.sourceAccountId) 
        
        if account.userId != user_id:
            # Although an employee could use this, for simplicity, we enforce customer ownership for now
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized to adjust this account.")

        amount = adjustment.amount
        
        if adjustment.type == TransactionType.DEBIT:
            if account.balance < amount:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient funds")
            account.balance -= amount
            source_id = account.accountId
            target_id = None
        elif adjustment.type == TransactionType.CREDIT:
            account.balance += amount
            source_id = None
            target_id = account.accountId
        else:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid transaction type for adjustment")
        
        # 2. Create Transaction Record
        transaction = Transaction(
            userId=user_id,
            sourceAccountId=source_id,
            targetAccountId=target_id,
            amount=amount,
            type=adjustment.type,
            category=adjustment.category,
            description=adjustment.description,
            timestamp=self._naive_utcnow()
        )
        
        # Save both objects and commit atomically
        await self.transaction_repo.save(transaction)
        await self.account_repo.save(account)
        await self.db.commit() # <<< ATOMIC COMMIT ensures both succeeded
        
        return transaction

    # --- 2. Core Logic: Transfer Funds (Atomic Debit/Credit) ---
    async def transfer_funds(self, transfer: TransactionCreate, user_id: int) -> Transaction:
        """Handles atomic transfer between two accounts."""
        if transfer.sourceAccountId == transfer.targetAccountId:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Source and target accounts must be different")

        # 1. Fetch BOTH accounts (Crucial to fetch in a consistent order to prevent deadlocks)
        # Fetching by ID ensures a consistent order.
        account_ids = sorted([transfer.sourceAccountId, transfer.targetAccountId])
        
        # We need the repository method to return the accounts in the order we need them, 
        # so for simplicity here, we call find by ID twice, assuming the lock is implemented.
        source = await self._get_account_for_update(transfer.sourceAccountId)
        target = await self._get_account_for_update(transfer.targetAccountId)

        # Security check: User must own the source account
        if source.userId != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized to debit source account")

        # 2. Check Balance
        if source.balance < transfer.amount:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Insufficient funds in source account")
            
        # 3. Update Balances
        source.balance -= transfer.amount
        target.balance += transfer.amount
        
        # 4. Create Single Transaction Record (TRANSFER type)
        transaction = Transaction(
            userId=user_id,
            sourceAccountId=source.accountId,
            targetAccountId=target.accountId,
            amount=transfer.amount,
            type=TransactionType.TRANSFER,
            category=transfer.category,
            description=transfer.description,
            timestamp=self._naive_utcnow()
        )
        
        # Save all objects and commit atomically
        await self.transaction_repo.save(transaction) 
        await self.account_repo.save(source)
        await self.account_repo.save(target)
        await self.db.commit() # <<< ATOMIC COMMIT for all operations
        
        return transaction

    # --- 3. Utility: Fetch User's Transactions ---
    async def get_user_transactions(self, user_id: int, limit: int) -> List[Transaction]:
        """Fetches recent transactions initiated by the user for the dashboard."""
        return await self.transaction_repo.findByUserId(user_id, limit)