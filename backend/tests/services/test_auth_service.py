"""
Unit tests for AuthenticationService.
Tests authentication logic including:
- Login with email/password validation
- Token generation (access + refresh)
- Refresh token validation
- Last login tracking
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import HTTPException, status
from datetime import datetime

from app.services.auth_service import AuthenticationService
from app.repository.user_repository import UserRepository
from app.security import TokenManager
from app.models.user_model import User, UserRole


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_user_repo():
    return MagicMock(spec=UserRepository)


@pytest.fixture
def mock_token_manager():
    return MagicMock(spec=TokenManager)


@pytest.fixture
def auth_service(mock_user_repo, mock_token_manager):
    return AuthenticationService(mock_user_repo, mock_token_manager)


@pytest.fixture
def sample_user():
    return User(
        userId=1,
        username="testuser",
        email="test@example.com",
        passwordHash="$2b$12$hashed_password",
        role=UserRole.CUSTOMER,
        createdAt=datetime.now(),
        lastLogin=None
    )


# ---------------------------------------------------------------------------
# Login Tests - Success Cases
# ---------------------------------------------------------------------------

@pytest.mark.anyio
@patch('app.security.verify_password')
async def test_login_success(mock_verify_password, auth_service, mock_user_repo, mock_token_manager, sample_user):
    """Test successful login with valid credentials."""
    mock_user_repo.findByEmail = AsyncMock(return_value=sample_user)
    mock_verify_password.return_value = True
    mock_token_manager.create_access_token.return_value = "access_token_123"
    mock_token_manager.create_refresh_token.return_value = "refresh_token_456"
    mock_user_repo.save = AsyncMock()
    
    result = await auth_service.login("test@example.com", "correct_password")
    
    assert result.access_token == "access_token_123"
    assert result.refresh_token == "refresh_token_456"
    assert result.token_type == "bearer"
    mock_user_repo.findByEmail.assert_called_once_with("test@example.com")
    mock_verify_password.assert_called_once_with("correct_password", sample_user.passwordHash)
    mock_token_manager.create_access_token.assert_called_once_with(data={"user_id": sample_user.userId, "role": sample_user.role.value})
    mock_token_manager.create_refresh_token.assert_called_once_with(data={"user_id": sample_user.userId})
    mock_user_repo.save.assert_called_once()  # lastLogin updated


@pytest.mark.anyio
@patch('app.security.verify_password')
async def test_login_updates_last_login(mock_verify_password, auth_service, mock_user_repo, mock_token_manager, sample_user):
    """Test that login updates lastLogin timestamp."""
    initial_last_login = sample_user.lastLogin
    mock_user_repo.findByEmail = AsyncMock(return_value=sample_user)
    mock_verify_password.return_value = True
    mock_token_manager.create_access_token.return_value = "access_token"
    mock_token_manager.create_refresh_token.return_value = "refresh_token"
    mock_user_repo.save = AsyncMock()
    
    await auth_service.login("test@example.com", "password")
    
    assert sample_user.lastLogin is not None
    assert sample_user.lastLogin != initial_last_login
    mock_user_repo.save.assert_called_once_with(sample_user)


@pytest.mark.anyio
@patch('app.security.verify_password')
async def test_login_with_different_roles(mock_verify_password, auth_service, mock_user_repo, mock_token_manager):
    """Test login for users with different roles."""
    # Admin user
    admin_user = User(userId=1, username="admin", email="admin@test.com", passwordHash="hash", role=UserRole.ADMIN, createdAt=datetime.now())
    mock_user_repo.findByEmail = AsyncMock(return_value=admin_user)
    mock_verify_password.return_value = True
    mock_token_manager.create_access_token.return_value = "admin_access"
    mock_token_manager.create_refresh_token.return_value = "admin_refresh"
    mock_user_repo.save = AsyncMock()
    
    result = await auth_service.login("admin@test.com", "password")
    
    token_data = mock_token_manager.create_access_token.call_args.kwargs["data"]
    assert token_data["role"] == UserRole.ADMIN.value


# ---------------------------------------------------------------------------
# Login Tests - Failure Cases
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_login_user_not_found(auth_service, mock_user_repo):
    """Test login fails when email doesn't exist."""
    mock_user_repo.findByEmail = AsyncMock(return_value=None)
    
    with pytest.raises(HTTPException) as exc_info:
        await auth_service.login("nonexistent@example.com", "password")
    
    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert "Incorrect" in exc_info.value.detail or "Invalid" in exc_info.value.detail
    mock_user_repo.findByEmail.assert_called_once_with("nonexistent@example.com")


@pytest.mark.anyio
@patch('app.security.verify_password')
async def test_login_wrong_password(mock_verify_password, auth_service, mock_user_repo, sample_user):
    """Test login fails with incorrect password."""
    mock_user_repo.findByEmail = AsyncMock(return_value=sample_user)
    mock_verify_password.return_value = False
    
    with pytest.raises(HTTPException) as exc_info:
        await auth_service.login("test@example.com", "wrong_password")
    
    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert "Incorrect" in exc_info.value.detail or "Invalid" in exc_info.value.detail
    mock_verify_password.assert_called_once_with("wrong_password", sample_user.passwordHash)


@pytest.mark.anyio
@patch('app.security.verify_password')
async def test_login_empty_password(mock_verify_password, auth_service, mock_user_repo, sample_user):
    """Test login with empty password."""
    mock_user_repo.findByEmail = AsyncMock(return_value=sample_user)
    mock_verify_password.return_value = False
    
    with pytest.raises(HTTPException) as exc_info:
        await auth_service.login("test@example.com", "")
    
    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.anyio
async def test_login_empty_email(auth_service, mock_user_repo):
    """Test login with empty email."""
    mock_user_repo.findByEmail = AsyncMock(return_value=None)
    
    with pytest.raises(HTTPException) as exc_info:
        await auth_service.login("", "password")
    
    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED


# ---------------------------------------------------------------------------
# Refresh Token Tests - Success Cases
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_refresh_token_success(auth_service, mock_user_repo, mock_token_manager, sample_user):
    """Test successful token refresh with valid refresh token."""
    mock_token_manager.validateToken.return_value = {"sub": "refresh", "user_id": 1}
    mock_user_repo.findById = AsyncMock(return_value=sample_user)
    mock_token_manager.create_access_token.return_value = "new_access_token"
    
    result = await auth_service.refresh("valid_refresh_token")
    
    assert result.access_token == "new_access_token"
    assert result.token_type == "bearer"
    mock_token_manager.validateToken.assert_called_once_with("valid_refresh_token")
    mock_user_repo.findById.assert_called_once_with(1)
    mock_token_manager.create_access_token.assert_called_once_with(data={"user_id": sample_user.userId, "role": sample_user.role.value})


@pytest.mark.anyio
async def test_refresh_token_preserves_role(auth_service, mock_user_repo, mock_token_manager):
    """Test that refreshed token preserves user role."""
    admin_user = User(userId=1, username="admin", email="admin@test.com", passwordHash="hash", role=UserRole.ADMIN, createdAt=datetime.now())
    mock_token_manager.validateToken.return_value = {"sub": "refresh", "user_id": 1}
    mock_user_repo.findById = AsyncMock(return_value=admin_user)
    mock_token_manager.create_access_token.return_value = "new_admin_token"
    
    result = await auth_service.refresh("refresh_token")
    
    token_data = mock_token_manager.create_access_token.call_args.kwargs["data"]
    assert token_data["role"] == UserRole.ADMIN.value


# ---------------------------------------------------------------------------
# Refresh Token Tests - Failure Cases
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_refresh_token_invalid(auth_service, mock_token_manager):
    """Test refresh fails with invalid token."""
    mock_token_manager.validateToken.side_effect = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid refresh token"
    )
    
    with pytest.raises(HTTPException) as exc_info:
        await auth_service.refresh("invalid_token")
    
    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert "Invalid refresh token" in exc_info.value.detail


@pytest.mark.anyio
async def test_refresh_token_user_not_found(auth_service, mock_user_repo, mock_token_manager):
    """Test refresh fails when user no longer exists."""
    mock_token_manager.validateToken.return_value = {"sub": "refresh", "user_id": 999}
    mock_user_repo.findById = AsyncMock(return_value=None)
    
    with pytest.raises(HTTPException) as exc_info:
        await auth_service.refresh("valid_refresh_token")
    
    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert "User not found" in exc_info.value.detail or "Invalid" in exc_info.value.detail
    mock_user_repo.findById.assert_called_once_with(999)


@pytest.mark.anyio
async def test_refresh_token_expired(auth_service, mock_token_manager):
    """Test refresh fails with expired token."""
    mock_token_manager.validateToken.side_effect = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token expired"
    )
    
    with pytest.raises(HTTPException) as exc_info:
        await auth_service.refresh("expired_token")
    
    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED


# ---------------------------------------------------------------------------
# Edge Cases and Integration Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
@patch('app.security.verify_password')
async def test_login_repository_error(mock_verify_password, auth_service, mock_user_repo):
    """Test login handles repository errors."""
    mock_user_repo.findByEmail = AsyncMock(side_effect=Exception("Database connection error"))
    
    with pytest.raises(Exception) as exc_info:
        await auth_service.login("test@example.com", "password")
    
    assert "Database connection error" in str(exc_info.value)


@pytest.mark.anyio
async def test_refresh_repository_error(auth_service, mock_user_repo, mock_token_manager):
    """Test refresh handles repository errors."""
    mock_token_manager.validateToken.return_value = {"sub": "refresh", "user_id": 1}
    mock_user_repo.findById = AsyncMock(side_effect=Exception("Database error"))
    
    with pytest.raises(Exception) as exc_info:
        await auth_service.refresh("valid_token")
    
    assert "Database error" in str(exc_info.value)


@pytest.mark.anyio
@patch('app.security.verify_password')
async def test_login_token_generation_error(mock_verify_password, auth_service, mock_user_repo, mock_token_manager, sample_user):
    """Test login handles token generation errors."""
    mock_user_repo.findByEmail = AsyncMock(return_value=sample_user)
    mock_verify_password.return_value = True
    mock_token_manager.create_access_token.side_effect = Exception("Token generation failed")
    
    with pytest.raises(Exception) as exc_info:
        await auth_service.login("test@example.com", "password")
    
    assert "Token generation failed" in str(exc_info.value)
