"""
Unit tests for TransactionService.
Tests business logic for transaction processing including:
- Balance adjustments (CREDIT/DEBIT)
- Fund transfers with atomic operations
- Balance validation and error handling
"""

import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException, status
from datetime import datetime
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.transaction_service import TransactionService
from app.repository.account_repository import AccountRepository
from app.repository.transaction_repository import TransactionRepository
from app.schemas.transaction_schema import TransactionCreate, AccountAdjustment
from app.models.account_model import Account
from app.models.transaction_model import Transaction
from app.enums.transaction_enum import TransactionType
from app.enums.account_enum import AccountType, AccountStatus


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_db():
    db = AsyncMock(spec=AsyncSession)
    db.commit = AsyncMock()
    db.rollback = AsyncMock()
    return db


@pytest.fixture
def mock_account_repo():
    repo = MagicMock(spec=AccountRepository)
    repo.findById = AsyncMock()
    repo.save = AsyncMock()
    return repo


@pytest.fixture
def mock_transaction_repo():
    repo = MagicMock(spec=TransactionRepository)
    repo.save = AsyncMock()
    return repo


@pytest.fixture
def transaction_service(mock_db, mock_account_repo, mock_transaction_repo):
    return TransactionService(mock_db, mock_account_repo, mock_transaction_repo)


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


# ---------------------------------------------------------------------------
# Balance Adjustment Tests - CREDIT
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_adjust_balance_credit_success(transaction_service, mock_db, mock_account_repo, mock_transaction_repo, sample_account):
    """Test successful credit transaction."""
    adjustment_data = AccountAdjustment(
        sourceAccountId=1,
        amount=Decimal("100.00"),
        type=TransactionType.CREDIT,
        category="Deposit",
        description="Deposit"
    )
    
    mock_account_repo.findById = AsyncMock(return_value=sample_account)
    mock_account_repo.save = AsyncMock()
    mock_transaction_repo.save = AsyncMock()
    
    result = await transaction_service.adjust_account_balance(adjustment_data, 1)
    
    assert sample_account.balance == Decimal("1100.00")  # 1000 + 100
    mock_db.commit.assert_called_once()
    mock_transaction_repo.save.assert_called_once()


@pytest.mark.anyio
async def test_adjust_balance_credit_large_amount(transaction_service, mock_db, mock_account_repo, mock_transaction_repo, sample_account):
    """Test credit with large amount."""
    adjustment_data = AccountAdjustment(
        sourceAccountId=1,
        amount=Decimal("50000.00"),
        type=TransactionType.CREDIT,
        category="Deposit",
        description="Large deposit"
    )
    
    mock_account_repo.findById = AsyncMock(return_value=sample_account)
    mock_account_repo.save = AsyncMock()
    mock_transaction_repo.save = AsyncMock()
    
    await transaction_service.adjust_account_balance(adjustment_data, 1)
    
    assert sample_account.balance == Decimal("51000.00")  # 1000 + 50000


# ---------------------------------------------------------------------------
# Balance Adjustment Tests - DEBIT
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_adjust_balance_debit_success(transaction_service, mock_db, mock_account_repo, mock_transaction_repo, sample_account):
    """Test successful debit transaction with sufficient balance."""
    adjustment_data = AccountAdjustment(
        sourceAccountId=1,
        amount=Decimal("100.00"),
        type=TransactionType.DEBIT,
        category="Withdrawal",
        description="Withdrawal"
    )
    
    sample_account.balance = Decimal("1000.00")
    mock_account_repo.findById = AsyncMock(return_value=sample_account)
    mock_account_repo.save = AsyncMock()
    mock_transaction_repo.save = AsyncMock()
    
    await transaction_service.adjust_account_balance(adjustment_data, 1)
    
    assert sample_account.balance == Decimal("900.00")  # 1000 - 100
    mock_db.commit.assert_called_once()


@pytest.mark.anyio
async def test_adjust_balance_debit_insufficient_funds(transaction_service, mock_db, mock_account_repo, sample_account):
    """Test debit fails when balance is insufficient."""
    adjustment_data = AccountAdjustment(
        sourceAccountId=1,
        amount=Decimal("2000.00"),
        type=TransactionType.DEBIT,
        category="Withdrawal",
        description="Withdrawal"
    )
    
    sample_account.balance = Decimal("1000.00")
    mock_account_repo.findById = AsyncMock(return_value=sample_account)
    
    with pytest.raises(HTTPException) as exc_info:
        await transaction_service.adjust_account_balance(adjustment_data, 1)
    
    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
    assert "Insufficient funds" in exc_info.value.detail
    mock_db.commit.assert_not_called()


@pytest.mark.anyio
async def test_adjust_balance_unauthorized_user(transaction_service, mock_db, mock_account_repo, sample_account):
    """Test adjustment fails when user doesn't own account."""
    adjustment_data = AccountAdjustment(
        sourceAccountId=1,
        amount=Decimal("100.00"),
        type=TransactionType.CREDIT,
        category="Deposit",
        description="Deposit"
    )
    
    sample_account.userId = 999
    mock_account_repo.findById = AsyncMock(return_value=sample_account)
    
    with pytest.raises(HTTPException) as exc_info:
        await transaction_service.adjust_account_balance(adjustment_data, 1)  # User 1 trying to access user 999's account
    
    assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
    assert "Unauthorized" in exc_info.value.detail


# ---------------------------------------------------------------------------
# Account Not Found Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_adjust_balance_account_not_found(transaction_service, mock_db, mock_account_repo):
    """Test balance adjustment fails when account doesn't exist."""
    adjustment_data = AccountAdjustment(
        sourceAccountId=999,
        amount=Decimal("100.00"),
        type=TransactionType.CREDIT,
        category="Deposit",
        description="Deposit"
    )
    
    mock_account_repo.findById = AsyncMock(return_value=None)
    
    with pytest.raises(HTTPException) as exc_info:
        await transaction_service.adjust_account_balance(adjustment_data, 1)
    
    assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    assert "not found" in exc_info.value.detail
    mock_db.commit.assert_not_called()


# ---------------------------------------------------------------------------
# Fund Transfer Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_transfer_funds_success(transaction_service, mock_db, mock_account_repo, mock_transaction_repo):
    """Test successful fund transfer between accounts."""
    transfer_request = TransactionCreate(
        sourceAccountId=1,
        targetAccountId=2,
        amount=Decimal("100.00"),
        category="Transfer",
        description="Transfer"
    )
    
    source_account = Account(accountId=1, userId=1, accountNumber="ACC-1", accountType=AccountType.SAVINGS, balance=Decimal("1000.00"), status=AccountStatus.ACTIVE, openedAt=datetime.now())
    target_account = Account(accountId=2, userId=2, accountNumber="ACC-2", accountType=AccountType.CHECKING, balance=Decimal("500.00"), status=AccountStatus.ACTIVE, openedAt=datetime.now())
    
    mock_account_repo.findById = AsyncMock(side_effect=[source_account, target_account])
    mock_account_repo.save = AsyncMock()
    mock_transaction_repo.save = AsyncMock()
    
    result = await transaction_service.transfer_funds(transfer_request, 1)
    
    assert source_account.balance == Decimal("900.00")  # 1000 - 100
    assert target_account.balance == Decimal("600.00")  # 500 + 100
    assert result.type == TransactionType.TRANSFER
    mock_db.commit.assert_called_once()


@pytest.mark.anyio
async def test_transfer_funds_insufficient_balance(transaction_service, mock_db, mock_account_repo):
    """Test transfer fails with insufficient funds."""
    transfer_request = TransactionCreate(
        sourceAccountId=1,
        targetAccountId=2,
        amount=Decimal("2000.00"),
        category="Transfer",
        description="Transfer"
    )
    
    source_account = Account(accountId=1, userId=1, accountNumber="ACC-1", accountType=AccountType.SAVINGS, balance=Decimal("1000.00"), status=AccountStatus.ACTIVE, openedAt=datetime.now())
    target_account = Account(accountId=2, userId=2, accountNumber="ACC-2", accountType=AccountType.CHECKING, balance=Decimal("500.00"), status=AccountStatus.ACTIVE, openedAt=datetime.now())
    
    mock_account_repo.findById = AsyncMock(side_effect=[source_account, target_account])
    
    with pytest.raises(HTTPException) as exc_info:
        await transaction_service.transfer_funds(transfer_request, 1)
    
    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
    assert "Insufficient funds" in exc_info.value.detail
    mock_db.commit.assert_not_called()


@pytest.mark.anyio
async def test_transfer_funds_same_account(transaction_service, mock_db):
    """Test transfer fails when source and target are same."""
    transfer_request = TransactionCreate(
        sourceAccountId=1,
        targetAccountId=1,
        amount=Decimal("100.00"),
        category="Transfer",
        description="Transfer"
    )
    
    with pytest.raises(HTTPException) as exc_info:
        await transaction_service.transfer_funds(transfer_request, 1)
    
    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
    assert ("same account" in exc_info.value.detail.lower() or "different" in exc_info.value.detail.lower())


@pytest.mark.anyio
async def test_transfer_funds_unauthorized_source(transaction_service, mock_db, mock_account_repo):
    """Test transfer fails when user doesn't own source account."""
    transfer_request = TransactionCreate(
        sourceAccountId=1,
        targetAccountId=2,
        amount=Decimal("100.00"),
        category="Transfer",
        description="Transfer"
    )
    
    source_account = Account(accountId=1, userId=999, accountNumber="ACC-1", accountType=AccountType.SAVINGS, balance=Decimal("1000.00"), status=AccountStatus.ACTIVE, openedAt=datetime.now())
    target_account = Account(accountId=2, userId=2, accountNumber="ACC-2", accountType=AccountType.CHECKING, balance=Decimal("500.00"), status=AccountStatus.ACTIVE, openedAt=datetime.now())
    
    mock_account_repo.findById = AsyncMock(side_effect=[source_account, target_account])
    
    with pytest.raises(HTTPException) as exc_info:
        await transaction_service.transfer_funds(transfer_request, 1)  # User 1 trying to use account owned by 999
    
    assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
    assert "Unauthorized" in exc_info.value.detail


@pytest.mark.anyio
async def test_transfer_funds_source_not_found(transaction_service, mock_db, mock_account_repo):
    """Test transfer fails when source account doesn't exist."""
    transfer_request = TransactionCreate(
        sourceAccountId=999,
        targetAccountId=2,
        amount=Decimal("100.00"),
        category="Transfer",
        description="Transfer"
    )
    
    mock_account_repo.findById = AsyncMock(return_value=None)
    
    with pytest.raises(HTTPException) as exc_info:
        await transaction_service.transfer_funds(transfer_request, 1)
    
    assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    assert "not found" in exc_info.value.detail


@pytest.mark.anyio
async def test_transfer_funds_target_not_found(transaction_service, mock_db, mock_account_repo):
    """Test transfer fails when target account doesn't exist."""
    transfer_request = TransactionCreate(
        sourceAccountId=1,
        targetAccountId=999,
        amount=Decimal("100.00"),
        category="Transfer",
        description="Transfer"
    )
    
    source_account = Account(accountId=1, userId=1, accountNumber="ACC-1", accountType=AccountType.SAVINGS, balance=Decimal("1000.00"), status=AccountStatus.ACTIVE, openedAt=datetime.now())
    
    mock_account_repo.findById = AsyncMock(side_effect=[source_account, None])
    
    with pytest.raises(HTTPException) as exc_info:
        await transaction_service.transfer_funds(transfer_request, 1)
    
    assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
    assert "not found" in exc_info.value.detail
