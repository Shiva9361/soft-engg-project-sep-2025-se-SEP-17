"""
Unit tests for AccountService.
Tests business logic for account management including:
- Account creation with user validation
- Account retrieval and ownership verification
- Authorization checks
"""

import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException, status
from datetime import datetime
from decimal import Decimal

from app.services.account_service import AccountService
from app.repository.account_repository import AccountRepository
from app.repository.user_repository import UserRepository
from app.schemas.account_schema import AccountCreate, AccountUpdate
from app.models.account_model import Account
from app.models.user_model import User, UserRole
from app.enums.account_enum import AccountType, AccountStatus


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_account_repo():
    return MagicMock(spec=AccountRepository)


@pytest.fixture
def mock_user_repo():
    return MagicMock(spec=UserRepository)


@pytest.fixture
def account_service(mock_account_repo, mock_user_repo):
    return AccountService(mock_account_repo, mock_user_repo)


@pytest.fixture
def sample_user():
    return User(
        userId=1,
        username="testuser",
        email="test@example.com",
        passwordHash="hashed",
        role=UserRole.CUSTOMER,
        createdAt=datetime.now()
    )


@pytest.fixture
def sample_account():
    return Account(
        accountId=1,
        userId=1,
        accountNumber="ACC-123456",
        accountType=AccountType.SAVINGS,
        balance=Decimal("1000.00"),
        status=AccountStatus.ACTIVE,
        openedAt=datetime.now()
    )


@pytest.fixture
def account_create_data():
    return AccountCreate(
        userId=1,
        accountType=AccountType.SAVINGS,
        initialDeposit=Decimal("500.00")
    )


# ---------------------------------------------------------------------------
# Account Creation Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_create_account_success(account_service, mock_user_repo, mock_account_repo, sample_user, sample_account, account_create_data):
    """Test successful account creation when user exists."""
    mock_user_repo.findById = AsyncMock(return_value=sample_user)
    mock_account_repo.create = AsyncMock(return_value=sample_account)
    
    result = await account_service.createAccount(account_create_data)
    
    assert result == sample_account
    mock_user_repo.findById.assert_called_once_with(1)
    mock_account_repo.create.assert_called_once_with(account_create_data)


@pytest.mark.anyio
async def test_create_account_user_not_found(account_service, mock_user_repo, mock_account_repo, account_create_data):
    """Test account creation fails when user doesn't exist."""
    mock_user_repo.findById = AsyncMock(return_value=None)
    
    with pytest.raises(HTTPException) as exc_info:
        await account_service.createAccount(account_create_data)
    
    assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    assert "User not found" in exc_info.value.detail
    mock_user_repo.findById.assert_called_once_with(1)
    mock_account_repo.create.assert_not_called()


@pytest.mark.anyio
async def test_create_account_with_different_user_id(account_service, mock_user_repo, mock_account_repo, sample_user, sample_account):
    """Test account creation for different user IDs."""
    account_data = AccountCreate(
        userId=999,
        accountType=AccountType.CHECKING,
        initialDeposit=Decimal("1000.00")
    )
    
    different_user = User(userId=999, username="other", email="other@test.com", passwordHash="hash", role=UserRole.CUSTOMER, createdAt=datetime.now())
    mock_user_repo.findById = AsyncMock(return_value=different_user)
    mock_account_repo.create = AsyncMock(return_value=sample_account)
    
    result = await account_service.createAccount(account_data)
    
    assert result == sample_account
    mock_user_repo.findById.assert_called_once_with(999)


# ---------------------------------------------------------------------------
# Get Accounts by User Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_accounts_by_user_id_success(account_service, mock_account_repo, sample_account):
    """Test successful retrieval of user accounts."""
    accounts = [sample_account, sample_account]
    mock_account_repo.findByUser = AsyncMock(return_value=accounts)
    
    result = await account_service.getAccountsByUserId(1)
    
    assert result == accounts
    assert len(result) == 2
    mock_account_repo.findByUser.assert_called_once_with(1)


@pytest.mark.anyio
async def test_get_accounts_by_user_id_empty(account_service, mock_account_repo):
    """Test retrieval when user has no accounts."""
    mock_account_repo.findByUser = AsyncMock(return_value=[])
    
    result = await account_service.getAccountsByUserId(1)
    
    assert result == []
    mock_account_repo.findByUser.assert_called_once_with(1)


@pytest.mark.anyio
async def test_get_accounts_by_user_id_multiple_users(account_service, mock_account_repo):
    """Test that correct accounts are retrieved for different users."""
    user1_accounts = [MagicMock(userId=1), MagicMock(userId=1)]
    user2_accounts = [MagicMock(userId=2)]
    
    mock_account_repo.findByUser = AsyncMock(side_effect=[user1_accounts, user2_accounts])
    
    result1 = await account_service.getAccountsByUserId(1)
    result2 = await account_service.getAccountsByUserId(2)
    
    assert len(result1) == 2
    assert len(result2) == 1
    assert mock_account_repo.findByUser.call_count == 2


# ---------------------------------------------------------------------------
# Get Account and Verify Owner Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_account_verify_owner_success(account_service, mock_account_repo, sample_account):
    """Test successful account retrieval with ownership verification."""
    mock_account_repo.findById = AsyncMock(return_value=sample_account)
    
    result = await account_service.getAccountByIdAndVerifyOwner(1, 1)
    
    assert result == sample_account
    mock_account_repo.findById.assert_called_once_with(1)


@pytest.mark.anyio
async def test_get_account_verify_owner_not_found(account_service, mock_account_repo):
    """Test account retrieval when account doesn't exist."""
    mock_account_repo.findById = AsyncMock(return_value=None)
    
    with pytest.raises(HTTPException) as exc_info:
        await account_service.getAccountByIdAndVerifyOwner(999, 1)
    
    assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    assert "Account not found" in exc_info.value.detail
    mock_account_repo.findById.assert_called_once_with(999)


@pytest.mark.anyio
async def test_get_account_verify_owner_forbidden(account_service, mock_account_repo, sample_account):
    """Test account access is forbidden for non-owner."""
    sample_account.userId = 1
    mock_account_repo.findById = AsyncMock(return_value=sample_account)
    
    with pytest.raises(HTTPException) as exc_info:
        await account_service.getAccountByIdAndVerifyOwner(1, 999)  # Different user
    
    assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
    assert "Not authorized" in exc_info.value.detail
    mock_account_repo.findById.assert_called_once_with(1)


@pytest.mark.anyio
async def test_get_account_verify_owner_correct_user(account_service, mock_account_repo, sample_account):
    """Test that only the account owner can access the account."""
    sample_account.userId = 5
    mock_account_repo.findById = AsyncMock(return_value=sample_account)
    
    # Should succeed for owner
    result = await account_service.getAccountByIdAndVerifyOwner(1, 5)
    assert result == sample_account
    
    # Should fail for different user
    with pytest.raises(HTTPException) as exc_info:
        await account_service.getAccountByIdAndVerifyOwner(1, 6)
    
    assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# Edge Cases and Validation Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_create_account_repository_error(account_service, mock_user_repo, mock_account_repo, sample_user, account_create_data):
    """Test account creation when repository raises an error."""
    mock_user_repo.findById = AsyncMock(return_value=sample_user)
    mock_account_repo.create = AsyncMock(side_effect=Exception("Database error"))
    
    with pytest.raises(Exception) as exc_info:
        await account_service.createAccount(account_create_data)
    
    assert "Database error" in str(exc_info.value)


@pytest.mark.anyio
async def test_get_accounts_repository_error(account_service, mock_account_repo):
    """Test error handling when repository fails."""
    mock_account_repo.findByUser = AsyncMock(side_effect=Exception("Connection error"))
    
    with pytest.raises(Exception) as exc_info:
        await account_service.getAccountsByUserId(1)
    
    assert "Connection error" in str(exc_info.value)


@pytest.mark.anyio
async def test_verify_owner_with_multiple_accounts(account_service, mock_account_repo):
    """Test ownership verification across multiple accounts."""
    account1 = Account(accountId=1, userId=10, accountNumber="ACC-1", accountType=AccountType.SAVINGS, balance=Decimal("100"), status=AccountStatus.ACTIVE, openedAt=datetime.now())
    account2 = Account(accountId=2, userId=20, accountNumber="ACC-2", accountType=AccountType.CHECKING, balance=Decimal("200"), status=AccountStatus.ACTIVE, openedAt=datetime.now())
    
    mock_account_repo.findById = AsyncMock(side_effect=[account1, account2])
    
    # User 10 can access account 1
    result1 = await account_service.getAccountByIdAndVerifyOwner(1, 10)
    assert result1.userId == 10
    
    # User 10 cannot access account 2
    with pytest.raises(HTTPException) as exc_info:
        await account_service.getAccountByIdAndVerifyOwner(2, 10)
    assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
