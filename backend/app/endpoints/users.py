from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from app import security
from app.security import oauth2_scheme, token_manager
from app.models.user_model import User, UserRole
from app.schemas.user_schema import AuthToken, UserResponse, UserCreate, UserUpdate, UserLogin
from ..dependencies import get_user_service, get_auth_service, get_account_service
from ..services.user_service import UserService
from ..services.auth_service import AuthenticationService
from ..enums.user_enum import UserRole
from ..schemas import account_schema
from ..services.account_service import AccountService
# from ..endpoints.accounts import create_account_function

router = APIRouter(tags=["User Management"])

# --- Authentication Endpoints (Maps to AuthenticationService methods) ---

@router.post("/auth/login", response_model=AuthToken)
async def login(
    user_login: UserLogin,
    auth_service: AuthenticationService = Depends(get_auth_service)
):
    """(C: AuthenticationService.login) Authenticate user and issue tokens."""
    return await auth_service.login(user_login.email, user_login.password)

@router.post("/auth/refresh", response_model=AuthToken)
async def refresh_token(
    refresh_token: str,
    auth_service: AuthenticationService = Depends(get_auth_service)
):
    """(C: AuthenticationService.refresh) Renew access token using refresh token."""
    return await auth_service.refresh(refresh_token)

# --- Dependency to get the current authenticated user ---
# This is required for `updateProfile` and `hasPermission` checks.
async def get_current_user(
    token_credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme), 
    user_service: UserService = Depends(get_user_service)
) -> User:
    token = token_credentials.credentials 

    payload = token_manager.validateToken(token)
    
    if not payload or payload.get("sub") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_id = payload.get("user_id")
    if user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token missing user ID")
        
    user = await user_service.getUserId(user_id)
    return user


async def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    """Dependency that ensures the current user has the ADMIN role."""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: Requires Admin privileges."
        )
    return current_user
# --- User Management Endpoints (Maps to UserService methods) ---

@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_new_user(
    user_data: UserCreate, 
    user_service: UserService = Depends(get_user_service),
    account_service: AccountService = Depends(get_account_service)
):
    """(C: UserService.createUser) Register a new user."""
    print("Password before hashing:", user_data.password)
    print("Type:", type(user_data.password), "Length:", len(user_data.password))
    
    user = await user_service.createUser(user_data)

    if user.role == UserRole.CUSTOMER:
        account_data = account_schema.AccountCreate(
            userId=user.userId,
        )
        await account_service.createAccount(account_data)
    return user

@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: int, 
    user_service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_user) # Requires authentication
):
    """(C: UserService.getUserId) Retrieve user details."""
    # Simple check: only ADMIN or the user themselves can view the profile
    if current_user.userId != user_id and current_user.role != UserRole.ADMIN:
         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this profile")
         
    return await user_service.getUserId(user_id)

@router.patch("/users/{user_id}", response_model=UserResponse)
async def update_user_profile(
    user_id: int,
    user_data: UserUpdate,
    user_service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_user)
):
    """(C: UserService.updateProfile) Update user details."""
    # Authorization check
    if current_user.userId != user_id and current_user.role != UserRole.ADMIN:
         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this profile")
         
    return await user_service.updateUser(user_id, user_data)

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    user_service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_user)
):
    """(C: UserService.deleteUser) Deletes a user account."""
    
    # 1. Authorization Check (RBAC)
    # Only ADMIN users are allowed to delete accounts.
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: Only administrators can delete user accounts."
        )
        
    # Optional: Prevent admin from deleting their own account (for self-preservation)
    if current_user.userId == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own active administrative account via this endpoint."
        )
        
    # 2. Execute Business Logic
    await user_service.deleteUser(user_id)
    
    # FastAPI returns 204 No Content for successful DELETE operations
    return {}