from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from ..enums.user_enum import UserRole

# --- (I: AuthToken) - Represents the Token response ---
class AuthToken(BaseModel):
    access_token: str = Field(..., description="The short-lived access token.")
    token_type: str = "bearer"
    refresh_token: str = Field(..., description="The long-lived token for renewal.")
    user_name: Optional[str] = None,
    user_role: Optional[UserRole] = None


# --- Base Schemas ---
class UserBase(BaseModel):
    username: str = Field(..., example="john.doe")
    email: str = Field(..., example="john.doe@bank.com")
    role: UserRole = Field(UserRole.CUSTOMER)
    status: Optional[str] = Field(None)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8)

# --- Response Schema (C: User attributes) ---
class UserResponse(UserBase):
    userId: int
    createdAt: datetime
    lastLogin: Optional[datetime] = None

    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    role: Optional[UserRole] = None

class UserLogin(BaseModel):
    # Using 'email' here, assuming that's what the user provides for login (as is common)
    email: str = Field(..., example="john.doe@bank.com") 
    password: str = Field(..., min_length=8)