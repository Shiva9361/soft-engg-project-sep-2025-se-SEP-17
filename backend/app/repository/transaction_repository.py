from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc
from ..models.transaction_model import Transaction

class TransactionRepository:
    """Implements the I: TransactionRepository methods for database access."""
    
    def __init__(self, db: AsyncSession):
        self.db = db

    # save(transaction: Transaction): Transaction
    async def save(self, transaction: Transaction) -> Transaction:
        self.db.add(transaction)
        # Note: We do NOT commit here. Commit is done in the Service layer 
        # to ensure atomicity with the Account balance updates.
        await self.db.flush() 
        await self.db.refresh(transaction)
        return transaction

    # findByUserId(userId: String, dateRange: DateRange): List<Transaction>
    async def findByUserId(self, user_id: int, limit: int = 100) -> List[Transaction]:
        """Fetches transactions initiated by the user, ordered by time."""
        result = await self.db.execute(
            select(Transaction)
            .filter(Transaction.userId == user_id)
            .order_by(desc(Transaction.timestamp))
            .limit(limit)
        )
        return result.scalars().all()