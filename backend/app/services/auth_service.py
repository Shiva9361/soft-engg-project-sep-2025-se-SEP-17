from datetime import datetime, timezone
from fastapi import HTTPException, status
from .. import models, security
from ..schemas.user_schema import AuthToken
from ..repository.user_repository import UserRepository

class AuthenticationService:
    """
    C: AuthenticationService: Handles login, token generation, and validation.
    - tokenManager: TokenManager (Dependency)
    """

    def __init__(self, user_repo: UserRepository, token_manager: security.TokenManager):
        self.user_repo = user_repo
        self.token_manager = token_manager

    # login(email: String, password: String): AuthToken
    async def login(self, email: str, password: str) -> AuthToken:
        user = await self.user_repo.findByEmail(email)

        # 1. Check user and password (authenticate method of the User entity)
        if not user or not security.verify_password(password, user.passwordHash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
            )
        
        # 2. Update lastLogin and save (part of the authentication process)
        user.lastLogin = datetime.now(timezone.utc).replace(tzinfo=None)
        await self.user_repo.save(user)

        # 3. Generate tokens
        access_token = self.token_manager.create_access_token(
            data={"user_id": user.userId, "role": user.role.value}
        )
        refresh_token = self.token_manager.create_refresh_token(
            data={"user_id": user.userId}
        )

        return AuthToken(access_token=access_token, refresh_token=refresh_token, user_name=user.username, user_role=user.role)

    # logout(token: String): void -> (Implementation skipped: JWTs are stateless, logout is client-side or needs DB for token blacklisting.)

    # refresh(token: String): AuthToken
    async def refresh(self, refresh_token: str) -> AuthToken:
        payload = self.token_manager.validateToken(refresh_token)

        if not payload or payload.get("sub") != "refresh":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token")

        user_id = payload.get("user_id")
        user = await self.user_repo.findById(user_id)

        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
        
        # Issue new access token
        new_access_token = self.token_manager.create_access_token(
            data={"user_id": user.userId, "role": user.role.value}
        )

        return AuthToken(access_token=new_access_token, refresh_token=refresh_token)