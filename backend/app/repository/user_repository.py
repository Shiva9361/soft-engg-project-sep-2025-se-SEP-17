from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from ..models import user_model # Relative import changed
from ..schemas import user_schema # Relative import changed
from ..enums import user_enum

class UserRepository:
    """Implements the I: UserRepository methods for database access."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # findById(id: String): User
    async def findById(self, user_id: int) -> Optional[user_model.User]:
        result = await self.db.execute(
            select(user_model.User).filter(user_model.User.userId == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_all_users(self) -> List[user_model.User]:
        """Fetches all user records from the database."""
        result = await self.db.execute(
            select(user_model.User)
        )
        return result.scalars().all()
    
    # findByEmail(email: String): User
    async def findByEmail(self, email: str) -> Optional[user_model.User]:
        result = await self.db.execute(
            select(user_model.User).filter(user_model.User.email == email)
        )
        return result.scalar_one_or_none()
    async def find_users_by_roles(self, roles: List[user_enum.UserRole], skip: int = 0, limit: int = 100) -> List[user_model.User]:
        """Fetches users matching a list of specified roles."""
        result = await self.db.execute(
            select(user_model.User)
            .filter(user_model.User.role.in_(roles))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    # save(user: User): User
    async def save(self, user: user_model.User) -> user_model.User:
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    # delete(id: String): void
    async def delete(self, user_id: int) -> None:
        user = await self.findById(user_id)
        if user:
            await self.db.delete(user)
            await self.db.commit()