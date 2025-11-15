from typing import List, Optional, Dict, Any
from fastapi import HTTPException, status
from .. import security
from app.models.user_model import User, UserRole
from ..schemas.user_schema import UserCreate, UserUpdate, UserResponse
from ..repository.user_repository import UserRepository
from .auth_service import AuthenticationService # Dependency
from .activity_log_service import ActivityLogService

class UserService:
    """
    C: UserService: Handles user CRUD and permission checks.
    - userRepository: UserRepository (Dependency)
    - authService: AuthenticationService (Dependency)
    """

    def __init__(self, user_repo: UserRepository, auth_service: AuthenticationService,activity_log_service:ActivityLogService):
        self.user_repo = user_repo
        self.auth_service = auth_service # Note: authService is used for dependency in the diagram, but we typically wouldn't use it for core CRUD.
        self.activity_log_service = activity_log_service

    # createUser(userData: Map): User
    async def createUser(self, user_data: UserCreate) -> User:
        # Check for existing email
        existing_user = await self.user_repo.findByEmail(user_data.email)
        if existing_user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
        
        # Hash the password
        hashed_password = security.get_password_hash(user_data.password)
        
        db_user = User(
            username=user_data.username,
            email=user_data.email,
            passwordHash=hashed_password,
            role=user_data.role
        )
        saved_user = await self.user_repo.save(db_user) # Save user first
        
        # --- ADD LOGGING CALL HERE ---
        action = "New Customer Registered" if saved_user.role == UserRole.CUSTOMER else "New Employee Added"
        
        await self.activity_log_service.log_activity(
            user_id=saved_user.userId,
            action=action,
            resource_type="USER",
            resource_id=str(saved_user.userId),
            meta_data={"email": saved_user.email, "role": saved_user.role.value}
        )
        # -----------------------------
        
        return saved_user

    # getUserId(userId: String): User
    async def getUserId(self, user_id: int) -> User:
        user = await self.user_repo.findById(user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return user
    
    async def get_all_users(self) -> List[User]:
        """Retrieves all users via the repository."""
        return await self.user_repo.get_all_users()
    
    async def get_employees(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Filters and retrieves only staff roles (Admin, Employee, Branch Officer)."""
        staff_roles = [UserRole.ADMIN, UserRole.EMPLOYEE, UserRole.BRANCH_OFFICER]
        return await self.user_repo.find_users_by_roles(staff_roles, skip, limit)
    
    # updateUser(userId: String, data: Map): void
    async def updateUser(self, user_id: int, data: UserUpdate) -> User:
        user = await self.getUserId(user_id) # Uses getUserId to check existence
        
        update_data: Dict[str, Any] = data.model_dump(exclude_unset=True)
        
        # Simple attribute update (no password change logic here)
        for key, value in update_data.items():
            setattr(user, key, value)
            
        return await self.user_repo.save(user)
    
    # deleteUser(userId: String): void
    async def deleteUser(self, user_id: int) -> None:
        user = await self.getUserId(user_id) # Check existence first
        await self.user_repo.delete(user_id)
        
    # hasPermission(permission: String): Boolean
    def hasPermission(self, user: User, required_role: UserRole) -> bool:
        # Simple role-based check: ADMIN can do anything
        if user.role == UserRole.ADMIN:
            return True
        
        # Check if the user's role is sufficient
        role_order = list(UserRole)
        user_role_index = role_order.index(user.role)
        required_role_index = role_order.index(required_role)
        
        return user_role_index >= required_role_index