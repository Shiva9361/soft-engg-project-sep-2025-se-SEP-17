"""
Test suite for the Users/Auth API endpoints.
Tests cover:
- User registration
- User login/authentication
- Token refresh
- User profile retrieval
- User profile update
- User deletion
- Authorization checks (role-based)
"""

import pytest
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock
from fastapi import status, HTTPException

from app.main import app
from app.dependencies import get_user_service, get_auth_service, get_account_service
from app.endpoints.users import get_current_user
from app.models.user_model import User
from app.enums.user_enum import UserRole
from app.services.user_service import UserService
from app.services.auth_service import AuthenticationService
from app.services.account_service import AccountService
from app.schemas.user_schema import UserResponse


# ---------------------------------------------------------------------------
# Helpers & Fixtures
# ---------------------------------------------------------------------------

def mock_user_response(user_id: int, username: str = "testuser", email: str = "test@example.com",
                       role: str = "CUSTOMER"):
    return UserResponse(
        userId=user_id,
        username=username,
        email=email,
        role=UserRole[role] if isinstance(role, str) else role,
        createdAt=datetime.now(),
        lastLogin=None
    )


def mock_auth_token_response(access_token: str = "access_token_123", refresh_token: str = "refresh_token_456",
                              user_name: str = "testuser", user_role: str = "CUSTOMER"):
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "refresh_token": refresh_token,
        "user_name": user_name,
        "user_role": user_role
    }


@pytest.fixture
def mock_user_service():
    svc = MagicMock(spec=UserService)
    svc.createUser = AsyncMock()
    svc.getUserId = AsyncMock()
    svc.updateUser = AsyncMock()
    svc.deleteUser = AsyncMock()
    return svc


@pytest.fixture
def mock_auth_service():
    svc = MagicMock(spec=AuthenticationService)
    svc.login = AsyncMock()
    svc.refresh = AsyncMock()
    return svc


@pytest.fixture
def mock_account_service():
    svc = MagicMock(spec=AccountService)
    svc.createAccount = AsyncMock()
    return svc


# Mock users
MOCK_ADMIN = User(userId=1, email="admin@test.com", role=UserRole.ADMIN, username="admin_user", createdAt=datetime.now())
MOCK_CUSTOMER_1 = User(userId=2, email="cust1@test.com", role=UserRole.CUSTOMER, username="cust_one", createdAt=datetime.now())
MOCK_CUSTOMER_2 = User(userId=3, email="cust2@test.com", role=UserRole.CUSTOMER, username="cust_two", createdAt=datetime.now())


def override_get_current_user(user: User):
    async def _override():
        return user
    return _override


# ---------------------------------------------------------------------------
# Authentication Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_login_success(client, mock_auth_service):
    """Test successful user login returns access and refresh tokens."""
    app.dependency_overrides[get_auth_service] = lambda: mock_auth_service
    
    mock_auth_service.login.return_value = mock_auth_token_response()
    
    resp = await client.post("/auth/login", json={
        "email": "test@example.com",
        "password": "password123"
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    mock_auth_service.login.assert_called_once()
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_login_invalid_credentials(client, mock_auth_service):
    """Test login with invalid credentials returns 401."""
    app.dependency_overrides[get_auth_service] = lambda: mock_auth_service
    
    mock_auth_service.login.side_effect = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials"
    )
    
    resp = await client.post("/auth/login", json={
        "email": "wrong@example.com",
        "password": "wrongpass"
    })
    
    assert resp.status_code == status.HTTP_401_UNAUTHORIZED
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_refresh_token_success(client, mock_auth_service):
    """Test token refresh returns new access token."""
    app.dependency_overrides[get_auth_service] = lambda: mock_auth_service
    
    mock_auth_service.refresh.return_value = mock_auth_token_response(
        access_token="new_access_token"
    )
    
    resp = await client.post("/auth/refresh?refresh_token=old_refresh_token")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["access_token"] == "new_access_token"
    mock_auth_service.refresh.assert_called_once_with("old_refresh_token")
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_refresh_token_invalid(client, mock_auth_service):
    """Test refresh with invalid token returns 401."""
    app.dependency_overrides[get_auth_service] = lambda: mock_auth_service
    
    mock_auth_service.refresh.side_effect = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid refresh token"
    )
    
    resp = await client.post("/auth/refresh?refresh_token=invalid_token")
    
    assert resp.status_code == status.HTTP_401_UNAUTHORIZED
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# User Registration Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_create_user_success(client, mock_user_service, mock_account_service):
    """Test successful user registration."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    
    mock_user_service.createUser.return_value = mock_user_response(
        10, "newuser", "newuser@example.com"
    )
    
    resp = await client.post("/users", json={
        "username": "newuser",
        "email": "newuser@example.com",
        "password": "securepass123",
        "role": "CUSTOMER"
    })
    
    assert resp.status_code == status.HTTP_201_CREATED
    data = resp.json()
    assert data["userId"] == 10
    assert data["username"] == "newuser"
    assert data["email"] == "newuser@example.com"
    mock_user_service.createUser.assert_called_once()
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_create_user_duplicate_email(client, mock_user_service, mock_account_service):
    """Test user registration with duplicate email returns 400."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    
    mock_user_service.createUser.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Email already exists"
    )
    
    resp = await client.post("/users", json={
        "username": "duplicate",
        "email": "existing@example.com",
        "password": "password123",
        "role": "CUSTOMER"
    })
    
    assert resp.status_code == status.HTTP_400_BAD_REQUEST
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_create_user_invalid_password(client, mock_user_service, mock_account_service):
    """Test user registration with short password returns 422."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    
    resp = await client.post("/users", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "short",  # Less than 8 characters
        "role": "CUSTOMER"
    })
    
    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# User Profile Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_user_by_id_self(client, mock_user_service):
    """Test user can retrieve their own profile."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    mock_user_service.getUserId.return_value = mock_user_response(
        MOCK_CUSTOMER_1.userId, MOCK_CUSTOMER_1.username, MOCK_CUSTOMER_1.email
    )
    
    resp = await client.get(f"/users/{MOCK_CUSTOMER_1.userId}")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["userId"] == MOCK_CUSTOMER_1.userId
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_user_by_id_admin_can_view_any(client, mock_user_service):
    """Test admin can view any user's profile."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    
    mock_user_service.getUserId.return_value = mock_user_response(
        MOCK_CUSTOMER_1.userId, MOCK_CUSTOMER_1.username, MOCK_CUSTOMER_1.email
    )
    
    resp = await client.get(f"/users/{MOCK_CUSTOMER_1.userId}")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["userId"] == MOCK_CUSTOMER_1.userId
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_user_by_id_unauthorized(client, mock_user_service):
    """Test user cannot view another user's profile."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    resp = await client.get(f"/users/{MOCK_CUSTOMER_2.userId}")
    
    assert resp.status_code == status.HTTP_403_FORBIDDEN
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_user_requires_authentication(client):
    """Test get user endpoint requires authentication."""
    resp = await client.get("/users/1")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# User Update Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_update_user_self(client, mock_user_service):
    """Test user can update their own profile."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    updated_user = mock_user_response(
        MOCK_CUSTOMER_1.userId, "updated_username", MOCK_CUSTOMER_1.email
    )
    mock_user_service.updateUser.return_value = updated_user
    
    resp = await client.patch(f"/users/{MOCK_CUSTOMER_1.userId}", json={
        "username": "updated_username"
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["username"] == "updated_username"
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_update_user_admin_can_update_any(client, mock_user_service):
    """Test admin can update any user's profile."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    
    updated_user = mock_user_response(
        MOCK_CUSTOMER_1.userId, MOCK_CUSTOMER_1.username, MOCK_CUSTOMER_1.email, "EMPLOYEE"
    )
    mock_user_service.updateUser.return_value = updated_user
    
    resp = await client.patch(f"/users/{MOCK_CUSTOMER_1.userId}", json={
        "role": "EMPLOYEE"
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["role"] == "EMPLOYEE"
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_update_user_unauthorized(client, mock_user_service):
    """Test user cannot update another user's profile."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    resp = await client.patch(f"/users/{MOCK_CUSTOMER_2.userId}", json={
        "username": "hacked"
    })
    
    assert resp.status_code == status.HTTP_403_FORBIDDEN
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_update_user_requires_authentication(client):
    """Test update user endpoint requires authentication."""
    resp = await client.patch("/users/1", json={"username": "test"})
    assert resp.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# User Deletion Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_delete_user_by_admin(client, mock_user_service):
    """Test admin can delete a user."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    
    mock_user_service.deleteUser.return_value = None
    
    resp = await client.delete(f"/{MOCK_CUSTOMER_1.userId}")
    
    assert resp.status_code == status.HTTP_204_NO_CONTENT
    mock_user_service.deleteUser.assert_called_once_with(MOCK_CUSTOMER_1.userId)
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_delete_user_non_admin_forbidden(client, mock_user_service):
    """Test non-admin cannot delete a user."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    resp = await client.delete(f"/{MOCK_CUSTOMER_2.userId}")
    
    assert resp.status_code == status.HTTP_403_FORBIDDEN
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_delete_user_admin_cannot_delete_self(client, mock_user_service):
    """Test admin cannot delete their own account."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    
    resp = await client.delete(f"/{MOCK_ADMIN.userId}")
    
    assert resp.status_code == status.HTTP_400_BAD_REQUEST
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_delete_user_requires_authentication(client):
    """Test delete user endpoint requires authentication."""
    resp = await client.delete("/1")
    assert resp.status_code == status.HTTP_403_FORBIDDEN
