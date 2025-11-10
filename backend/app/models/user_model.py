from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, timezone
from app.database import Base
from app.enums.user_enum import UserRole

def naive_utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)

# --- User Entity (C: User) ---
class User(Base):
    __tablename__ = "users"

    # Attributes (all are fields in the diagram)
    userId: Mapped[int] = mapped_column("id", primary_key=True)  # Mapped to 'userId'
    username: Mapped[str] = mapped_column(String, unique=True, index=True)
    email: Mapped[str] = mapped_column(String, unique=True)
    passwordHash: Mapped[str] = mapped_column("hashed_password", String) # Renamed to match diagram
    
    role: Mapped[UserRole] = mapped_column(SQLEnum(UserRole), default=UserRole.CUSTOMER)

    createdAt: Mapped[datetime] = mapped_column("created_at", DateTime, default=naive_utcnow)
    lastLogin: Mapped[datetime | None] = mapped_column("last_login", DateTime, nullable=True)
    
    # Methods (implemented in the service layer or security utils)
    # authenticate(password: String): Boolean -> Implemented in AuthenticationService
    # updateProfile(data: Map): void -> Implemented in UserService
    # hasPermission(permission: String): Boolean -> Implemented in UserService
    
    def __repr__(self) -> str:
        return f"<User(userId={self.userId}, username='{self.username}')>"