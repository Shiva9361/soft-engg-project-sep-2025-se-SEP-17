"""
Unit tests for AccountRepository.
Tests database operations for account management.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal

from app.repository.account_repository import AccountRepository
from app.models.account_model import Account
from app.models.user_model import User
from app.enums.account_enum import AccountType
from app.enums.user_enum import UserRole
from app.schemas.account_schema import AccountCreate


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
async def account_repo(db_session: AsyncSession):
    return AccountRepository(db_session)


@pytest.fixture
async def sample_user(db_session: AsyncSession):
    user = User(username="acctest_user", email="accountuser@example.com", passwordHash="hashed_pass", role=UserRole.CUSTOMER)
    db_session.add(user)
    await db_session.flush()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def sample_account(db_session: AsyncSession, sample_user):
    account = Account(
        userId=sample_user.userId,
        accountType=AccountType.SAVINGS,
        accountNumber="1234567890",
        balance=Decimal("1000.00")
    )
    db_session.add(account)
    await db_session.flush()
    await db_session.refresh(account)
    return account


# ---------------------------------------------------------------------------
# Account Repository Tests
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_save_account(account_repo, sample_user):
    """Test saving a new account."""
    account = Account(
        userId=sample_user.userId,
        accountType=AccountType.CHECKING,
        accountNumber="9876543210",
        balance=Decimal("500.00")
    )
    
    saved_account = await account_repo.save(account)
    
    assert saved_account.accountId is not None
    assert saved_account.userId == sample_user.userId
    assert saved_account.accountNumber == "9876543210"
    assert saved_account.balance == Decimal("500.00")


@pytest.mark.asyncio
async def test_find_by_id(account_repo, sample_account):
    """Test finding account by ID."""
    found_account = await account_repo.findById(sample_account.accountId)
    
    assert found_account is not None
    assert found_account.accountId == sample_account.accountId
    assert found_account.accountNumber == sample_account.accountNumber


@pytest.mark.asyncio
async def test_find_by_id_not_found(account_repo):
    """Test finding non-existent account."""
    found_account = await account_repo.findById(99999)
    
    assert found_account is None


@pytest.mark.asyncio
async def test_find_by_user(account_repo, sample_user, db_session):
    """Test finding all accounts for a user."""
    # Create multiple accounts for the user
    account1 = Account(
        userId=sample_user.userId,
        accountType=AccountType.SAVINGS,
        accountNumber="1111111111",
        balance=Decimal("1000.00")
    )
    account2 = Account(
        userId=sample_user.userId,
        accountType=AccountType.CHECKING,
        accountNumber="2222222222",
        balance=Decimal("2000.00")
    )
    db_session.add_all([account1, account2])
    await db_session.flush()
    
    accounts = await account_repo.findByUser(sample_user.userId)
    
    assert len(accounts) >= 2
    account_numbers = [a.accountNumber for a in accounts]
    assert "1111111111" in account_numbers
    assert "2222222222" in account_numbers


@pytest.mark.asyncio
async def test_find_by_user_no_accounts(account_repo, sample_user):
    """Test finding accounts for user with no accounts."""
    # Create a new user without accounts
    new_user_id = sample_user.userId + 1000
    
    accounts = await account_repo.findByUser(new_user_id)
    
    assert len(accounts) == 0


@pytest.mark.asyncio
async def test_create_account(account_repo, sample_user):
    """Test creating account with auto-generated account number."""
    account_data = AccountCreate(
        userId=sample_user.userId,
        accountType=AccountType.SAVINGS
    )
    
    created_account = await account_repo.create(account_data)
    
    assert created_account.accountId is not None
    assert created_account.userId == sample_user.userId
    assert created_account.accountType == AccountType.SAVINGS
    assert len(created_account.accountNumber) == 10
    assert created_account.accountNumber.isdigit()
    assert created_account.balance == Decimal("0.00")


@pytest.mark.asyncio
async def test_create_multiple_accounts_unique_numbers(account_repo, sample_user):
    """Test that created accounts have unique account numbers."""
    account_data = AccountCreate(
        userId=sample_user.userId,
        accountType=AccountType.SAVINGS
    )
    
    account1 = await account_repo.create(account_data)
    account2 = await account_repo.create(account_data)
    
    assert account1.accountNumber != account2.accountNumber


@pytest.mark.asyncio
async def test_update_account_balance(account_repo, sample_account):
    """Test updating account balance."""
    sample_account.balance = Decimal("5000.00")
    
    updated_account = await account_repo.save(sample_account)
    
    assert updated_account.balance == Decimal("5000.00")
    
    # Verify persistence
    found_account = await account_repo.findById(sample_account.accountId)
    assert found_account.balance == Decimal("5000.00")


@pytest.mark.asyncio
async def test_account_type_persistence(account_repo, sample_user, db_session):
    """Test different account types are persisted correctly."""
    account_types = [AccountType.SAVINGS, AccountType.CHECKING, AccountType.LOAN]
    
    for acc_type in account_types:
        account = Account(
            userId=sample_user.userId,
            accountType=acc_type,
            accountNumber=f"{acc_type.value}1234567",
            balance=Decimal("100.00")
        )
        db_session.add(account)
    await db_session.flush()
    
    accounts = await account_repo.findByUser(sample_user.userId)
    saved_types = {a.accountType for a in accounts}
    
    for acc_type in account_types:
        assert acc_type in saved_types
