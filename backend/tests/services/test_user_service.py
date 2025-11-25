"""
Unit tests for UserService.
Tests user management logic including:
- User creation with email validation and password hashing
- User retrieval and queries
- User updates and deletion
- Role-based permission checks
- Activity logging integration
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import HTTPException, status
from datetime import datetime

from app.services.user_service import UserService
from app.repository.user_repository import UserRepository
from app.services.auth_service import AuthenticationService
from app.repository.activity_log_repository import ActivityLogRepository
from app.models.user_model import User, UserRole
from app.schemas.user_schema import UserCreate, UserUpdate


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_user_repo():
    return MagicMock(spec=UserRepository)


@pytest.fixture
def mock_auth_service():
    return MagicMock(spec=AuthenticationService)


@pytest.fixture
def mock_activity_log_repo():
    return MagicMock(spec=ActivityLogRepository)


@pytest.fixture
def user_service(mock_user_repo, mock_auth_service, mock_activity_log_repo):
    return UserService(mock_user_repo, mock_auth_service, mock_activity_log_repo)


@pytest.fixture
def sample_user():
    return User(
        userId=1,
        username="testuser",
        email="test@example.com",
        passwordHash="hashed_password",
        role=UserRole.CUSTOMER,
        createdAt=datetime.now()
    )


@pytest.fixture
def user_create_data():
    return UserCreate(
        username="newuser",
        email="new@example.com",
        password="SecurePass123",
        role=UserRole.CUSTOMER
    )


# ---------------------------------------------------------------------------
# User Creation Tests - Success Cases
# ---------------------------------------------------------------------------

@pytest.mark.anyio
@patch('app.security.get_password_hash')
async def test_create_user_success(mock_get_password_hash, user_service, mock_user_repo, mock_activity_log_repo, user_create_data, sample_user):
    """Test successful user creation with unique email."""
    mock_user_repo.findByEmail = AsyncMock(return_value=None)  # Email not exists
    mock_get_password_hash.return_value = "hashed_SecurePass123"
    mock_user_repo.save = AsyncMock(return_value=sample_user)
    mock_activity_log_repo.log_activity = AsyncMock()
    
    result = await user_service.createUser(user_create_data)
    
    assert result == sample_user
    mock_user_repo.findByEmail.assert_called_once_with("new@example.com")
    mock_get_password_hash.assert_called_once_with("SecurePass123")
    mock_user_repo.save.assert_called_once()
    mock_activity_log_repo.log_activity.assert_called_once()  # Activity logged


@pytest.mark.anyio
@patch('app.security.get_password_hash')
async def test_create_user_with_different_roles(mock_get_password_hash, user_service, mock_user_repo, mock_activity_log_repo):
    """Test user creation for different roles."""
    admin_data = UserCreate(username="admin", email="admin@test.com", password="AdminPass", role=UserRole.ADMIN)
    admin_user = User(userId=2, username="admin", email="admin@test.com", passwordHash="hashed", role=UserRole.ADMIN, createdAt=datetime.now())
    
    mock_user_repo.findByEmail = AsyncMock(return_value=None)
    mock_get_password_hash.return_value = "hashed_AdminPass"
    mock_user_repo.save = AsyncMock(return_value=admin_user)
    mock_activity_log_repo.log_activity = AsyncMock()
    
    result = await user_service.createUser(admin_data)
    
    assert result.role == UserRole.ADMIN
    assert result.email == "admin@test.com"


@pytest.mark.anyio
@patch('app.security.get_password_hash')
async def test_create_user_password_hashed(mock_get_password_hash, user_service, mock_user_repo, mock_activity_log_repo, user_create_data, sample_user):
    """Test that password is hashed before storing."""
    mock_user_repo.findByEmail = AsyncMock(return_value=None)
    mock_get_password_hash.return_value = "securely_hashed_password"
    mock_user_repo.save = AsyncMock(return_value=sample_user)
    mock_activity_log_repo.log_activity = AsyncMock()
    
    await user_service.createUser(user_create_data)
    
    # Verify password was hashed
    create_call_args = mock_user_repo.save.call_args[0][0]
    assert create_call_args.passwordHash == "securely_hashed_password"
    mock_get_password_hash.assert_called_once_with("SecurePass123")


# ---------------------------------------------------------------------------
# User Creation Tests - Failure Cases
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_create_user_duplicate_email(user_service, mock_user_repo, sample_user, user_create_data):
    """Test user creation fails with duplicate email."""
    mock_user_repo.findByEmail = AsyncMock(return_value=sample_user)  # Email exists
    
    with pytest.raises(HTTPException) as exc_info:
        await user_service.createUser(user_create_data)
    
    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
    assert "Email already registered" in exc_info.value.detail or "already exists" in exc_info.value.detail
    mock_user_repo.findByEmail.assert_called_once_with("new@example.com")
    mock_user_repo.save.assert_not_called()


@pytest.mark.anyio
@patch('app.security.get_password_hash')
async def test_create_user_repository_error(mock_get_password_hash, user_service, mock_user_repo, user_create_data):
    """Test user creation handles repository errors."""
    mock_user_repo.findByEmail = AsyncMock(return_value=None)
    mock_get_password_hash.return_value = "hashed"
    mock_user_repo.save = AsyncMock(side_effect=Exception("Database error"))
    
    with pytest.raises(Exception) as exc_info:
        await user_service.createUser(user_create_data)
    
    assert "Database error" in str(exc_info.value)


# ---------------------------------------------------------------------------
# Get User Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_user_by_id_success(user_service, mock_user_repo, sample_user):
    """Test successful user retrieval by ID."""
    mock_user_repo.findById = AsyncMock(return_value=sample_user)
    
    result = await user_service.getUserId(1)
    
    assert result == sample_user
    mock_user_repo.findById.assert_called_once_with(1)


@pytest.mark.anyio
async def test_get_user_by_id_not_found(user_service, mock_user_repo):
    """Test user retrieval fails when user doesn't exist."""
    mock_user_repo.findById = AsyncMock(return_value=None)
    
    with pytest.raises(HTTPException) as exc_info:
        await user_service.getUserId(999)
    
    assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    assert "User not found" in exc_info.value.detail
    mock_user_repo.findById.assert_called_once_with(999)


@pytest.mark.anyio
async def test_get_all_users(user_service, mock_user_repo, sample_user):
    """Test retrieval of all users."""
    users = [sample_user, sample_user]
    mock_user_repo.get_all_users = AsyncMock(return_value=users)
    
    result = await user_service.get_all_users()
    
    assert result == users
    assert len(result) == 2
    mock_user_repo.get_all_users.assert_called_once()


@pytest.mark.anyio
async def test_get_all_users_empty(user_service, mock_user_repo):
    """Test get all users when no users exist."""
    mock_user_repo.get_all_users = AsyncMock(return_value=[])
    
    result = await user_service.get_all_users()
    
    assert result == []


# ---------------------------------------------------------------------------
# Get Employees Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_employees_success(user_service, mock_user_repo):
    """Test retrieval of staff/employee users."""
    employee1 = User(userId=1, username="emp1", email="emp1@test.com", passwordHash="hash", role=UserRole.EMPLOYEE, createdAt=datetime.now())
    employee2 = User(userId=2, username="emp2", email="emp2@test.com", passwordHash="hash", role=UserRole.ADMIN, createdAt=datetime.now())
    
    mock_user_repo.find_users_by_roles = AsyncMock(return_value=[employee1, employee2])
    
    result = await user_service.get_employees()
    
    assert len(result) == 2
    assert result[0].role == UserRole.EMPLOYEE
    assert result[1].role == UserRole.ADMIN
    mock_user_repo.find_users_by_roles.assert_called_once()


@pytest.mark.anyio
async def test_get_employees_empty(user_service, mock_user_repo):
    """Test get employees when no staff exists."""
    mock_user_repo.find_users_by_roles = AsyncMock(return_value=[])
    
    result = await user_service.get_employees()
    
    assert result == []


# ---------------------------------------------------------------------------
# Update User Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_update_user_success(user_service, mock_user_repo, sample_user):
    """Test successful user update."""
    update_data = UserUpdate(username="updatedname", email="updated@test.com")
    mock_user_repo.findById = AsyncMock(return_value=sample_user)
    mock_user_repo.save = AsyncMock(return_value=sample_user)
    
    result = await user_service.updateUser(1, update_data)
    
    assert result == sample_user
    mock_user_repo.findById.assert_called_once_with(1)
    mock_user_repo.save.assert_called_once_with(sample_user)


@pytest.mark.anyio
async def test_update_user_not_found(user_service, mock_user_repo):
    """Test update fails when user doesn't exist."""
    update_data = UserUpdate(username="newname")
    mock_user_repo.findById = AsyncMock(return_value=None)
    
    with pytest.raises(HTTPException) as exc_info:
        await user_service.updateUser(999, update_data)
    
    assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    mock_user_repo.save.assert_not_called()


@pytest.mark.anyio
async def test_update_user_partial(user_service, mock_user_repo, sample_user):
    """Test partial user update (only some fields)."""
    update_data = UserUpdate(username="newname")  # Only username
    original_email = sample_user.email
    mock_user_repo.findById = AsyncMock(return_value=sample_user)
    mock_user_repo.save = AsyncMock(return_value=sample_user)
    
    result = await user_service.updateUser(1, update_data)
    
    assert sample_user.username == "newname"
    assert sample_user.email == original_email  # Email unchanged


# ---------------------------------------------------------------------------
# Delete User Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_delete_user_success(user_service, mock_user_repo, sample_user):
    """Test successful user deletion."""
    mock_user_repo.findById = AsyncMock(return_value=sample_user)
    mock_user_repo.delete = AsyncMock()
    
    result = await user_service.deleteUser(1)
    
    assert result is None  # Method returns None
    mock_user_repo.findById.assert_called_once_with(1)
    mock_user_repo.delete.assert_called_once_with(1)


@pytest.mark.anyio
async def test_delete_user_not_found(user_service, mock_user_repo):
    """Test delete fails when user doesn't exist."""
    mock_user_repo.findById = AsyncMock(return_value=None)
    
    with pytest.raises(HTTPException) as exc_info:
        await user_service.deleteUser(999)
    
    assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    mock_user_repo.delete.assert_not_called()


# ---------------------------------------------------------------------------
# Permission Check Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_has_permission_admin(user_service):
    """Test permission check for admin role."""
    admin_user = User(userId=1, username="admin", email="admin@test.com", passwordHash="hash", role=UserRole.ADMIN, createdAt=datetime.now())
    
    result = user_service.hasPermission(admin_user, UserRole.ADMIN)
    
    assert result is True


@pytest.mark.anyio
async def test_has_permission_employee(user_service):
    """Test permission check for employee role."""
    employee = User(userId=1, username="emp", email="emp@test.com", passwordHash="hash", role=UserRole.EMPLOYEE, createdAt=datetime.now())
    
    result = user_service.hasPermission(employee, UserRole.EMPLOYEE)
    
    assert result is True


@pytest.mark.anyio
async def test_has_permission_denied(user_service):
    """Test permission check fails for insufficient role."""
    customer = User(userId=1, username="cust", email="cust@test.com", passwordHash="hash", role=UserRole.CUSTOMER, createdAt=datetime.now())
    
    result = user_service.hasPermission(customer, UserRole.ADMIN)
    
    assert result is False


@pytest.mark.anyio
async def test_has_permission_customer(user_service):
    """Test permission check for customer role."""
    customer = User(userId=1, username="cust", email="cust@test.com", passwordHash="hash", role=UserRole.CUSTOMER, createdAt=datetime.now())
    
    result = user_service.hasPermission(customer, UserRole.CUSTOMER)
    
    assert result is True


@pytest.mark.anyio
async def test_has_permission_hierarchy(user_service):
    """Test permission hierarchy (admin can do everything)."""
    admin = User(userId=1, username="admin", email="admin@test.com", passwordHash="hash", role=UserRole.ADMIN, createdAt=datetime.now())
    
    # Admin should have all permissions
    assert user_service.hasPermission(admin, UserRole.ADMIN) is True
    assert user_service.hasPermission(admin, UserRole.EMPLOYEE) is True
    assert user_service.hasPermission(admin, UserRole.CUSTOMER) is True


# ---------------------------------------------------------------------------
# Edge Cases and Integration Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_update_user_repository_error(user_service, mock_user_repo, sample_user):
    """Test update handles repository errors."""
    update_data = UserUpdate(username="newname")
    mock_user_repo.findById = AsyncMock(return_value=sample_user)
    mock_user_repo.save = AsyncMock(side_effect=Exception("Update failed"))
    
    with pytest.raises(Exception) as exc_info:
        await user_service.updateUser(1, update_data)
    
    assert "Update failed" in str(exc_info.value)


@pytest.mark.anyio
async def test_delete_user_repository_error(user_service, mock_user_repo, sample_user):
    """Test delete handles repository errors."""
    mock_user_repo.findById = AsyncMock(return_value=sample_user)
    mock_user_repo.delete = AsyncMock(side_effect=Exception("Delete failed"))
    
    with pytest.raises(Exception) as exc_info:
        await user_service.deleteUser(1)
    
    assert "Delete failed" in str(exc_info.value)
