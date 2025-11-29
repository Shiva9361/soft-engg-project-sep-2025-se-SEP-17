"""
Unit tests for TransactionRepository.
Tests database operations for transaction management.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal
from datetime import datetime, timedelta

from app.repository.transaction_repository import TransactionRepository
from app.models.transaction_model import Transaction
from app.models.user_model import User
from app.models.account_model import Account
from app.enums.transaction_enum import TransactionType
from app.enums.user_enum import UserRole
from app.enums.account_enum import AccountType


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
async def transaction_repo(db_session: AsyncSession):
    return TransactionRepository(db_session)


@pytest.fixture
async def sample_user(db_session: AsyncSession):
    user = User(
        username="txuser",
        email="txuser@example.com",
        passwordHash="hashed_pass",
        role=UserRole.CUSTOMER
    )
    db_session.add(user)
    await db_session.flush()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def sample_account(db_session: AsyncSession, sample_user: User):
    account = Account(
        userId=sample_user.userId,
        accountType=AccountType.SAVINGS,
        accountNumber="1234567890",
        balance=Decimal("5000.00")
    )
    db_session.add(account)
    await db_session.flush()
    await db_session.refresh(account)
    return account


@pytest.fixture
async def sample_transaction(db_session: AsyncSession, sample_user: User, sample_account: Account):
    transaction = Transaction(
        userId=sample_user.userId,
        sourceAccountId=sample_account.accountId,
        amount=Decimal("100.00"),
        type=TransactionType.CREDIT,
        category="SALARY",
        description="Test deposit"
    )
    db_session.add(transaction)
    await db_session.flush()
    await db_session.refresh(transaction)
    return transaction


# ---------------------------------------------------------------------------
# Transaction Repository Tests
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_save_transaction(transaction_repo, sample_user, sample_account, db_session):
    """Test saving a new transaction."""
    transaction = Transaction(
        userId=sample_user.userId,
        sourceAccountId=sample_account.accountId,
        amount=Decimal("250.00"),
        type=TransactionType.DEBIT,
        category="ATM",
        description="Cash withdrawal"
    )
    
    saved_tx = await transaction_repo.save(transaction)
    await db_session.flush()
    
    assert saved_tx.transactionId is not None
    assert saved_tx.amount == Decimal("250.00")
    assert saved_tx.type == TransactionType.DEBIT


@pytest.mark.asyncio
async def test_find_by_user_id(transaction_repo, sample_user, sample_account, db_session):
    """Test finding transactions by user ID."""
    # Create multiple transactions
    for i in range(3):
        tx = Transaction(
            userId=sample_user.userId,
            sourceAccountId=sample_account.accountId,
            amount=Decimal(f"{100 + i * 10}.00"),
            type=TransactionType.CREDIT,
            category="TEST",
            description=f"Transaction {i}"
        )
        db_session.add(tx)
    await db_session.flush()
    
    transactions = await transaction_repo.findByUserId(sample_user.userId)
    
    assert len(transactions) >= 3


@pytest.mark.asyncio
async def test_find_by_user_id_with_limit(transaction_repo, sample_user, sample_account, db_session):
    """Test finding transactions with limit."""
    # Create 5 transactions
    for i in range(5):
        tx = Transaction(
            userId=sample_user.userId,
            sourceAccountId=sample_account.accountId,
            amount=Decimal("50.00"),
            type=TransactionType.CREDIT,
            category="TEST",
            description=f"Transaction {i}"
        )
        db_session.add(tx)
    await db_session.flush()
    
    transactions = await transaction_repo.findByUserId(sample_user.userId, limit=3)
    
    assert len(transactions) == 3


@pytest.mark.asyncio
async def test_find_by_user_id_with_date_filter(transaction_repo, sample_user, sample_account, db_session):
    """Test finding transactions with date filter."""
    # Create transaction with specific timestamp
    past_date = datetime.utcnow() - timedelta(days=10)
    recent_date = datetime.utcnow() - timedelta(days=1)
    
    old_tx = Transaction(
        userId=sample_user.userId,
        sourceAccountId=sample_account.accountId,
        amount=Decimal("100.00"),
        type=TransactionType.CREDIT,
        category="OLD",
        description="Old transaction",
        timestamp=past_date
    )
    db_session.add(old_tx)
    
    recent_tx = Transaction(
        userId=sample_user.userId,
        sourceAccountId=sample_account.accountId,
        amount=Decimal("200.00"),
        type=TransactionType.CREDIT,
        category="RECENT",
        description="Recent transaction",
        timestamp=recent_date
    )
    db_session.add(recent_tx)
    await db_session.flush()
    
    # Find only transactions from last 5 days
    start_date = datetime.utcnow() - timedelta(days=5)
    transactions = await transaction_repo.findByUserId(sample_user.userId, start_date=start_date)
    
    # Should only get recent transaction
    categories = [tx.category for tx in transactions]
    assert "RECENT" in categories
    assert "OLD" not in categories


@pytest.mark.asyncio
async def test_get_all_transactions(transaction_repo, db_session, sample_user, sample_account):
    """Test getting all transactions."""
    # Create transactions
    for i in range(3):
        tx = Transaction(
            userId=sample_user.userId,
            sourceAccountId=sample_account.accountId,
            amount=Decimal(f"{50 + i * 10}.00"),
            type=TransactionType.CREDIT,
            category="TEST",
            description=f"Transaction {i}"
        )
        db_session.add(tx)
    await db_session.flush()
    
    all_transactions = await transaction_repo.get_all_transactions()
    
    assert len(all_transactions) >= 3


@pytest.mark.asyncio
async def test_transaction_type_persistence(transaction_repo, sample_user, sample_account, db_session):
    """Test different transaction types are persisted correctly."""
    tx_types = [TransactionType.DEBIT, TransactionType.CREDIT, TransactionType.TRANSFER]
    
    for tx_type in tx_types:
        tx = Transaction(
            userId=sample_user.userId,
            sourceAccountId=sample_account.accountId,
            amount=Decimal("100.00"),
            type=tx_type,
            category="TEST",
            description=f"Test {tx_type.value}"
        )
        db_session.add(tx)
    await db_session.flush()
    
    all_txs = await transaction_repo.findByUserId(sample_user.userId)
    saved_types = {tx.type for tx in all_txs}
    
    for tx_type in tx_types:
        assert tx_type in saved_types


@pytest.mark.asyncio
async def test_transaction_ordering(transaction_repo, sample_user, sample_account, db_session):
    """Test that transactions are ordered by timestamp descending."""
    # Create transactions at different times
    tx1 = Transaction(
        userId=sample_user.userId,
        sourceAccountId=sample_account.accountId,
        amount=Decimal("100.00"),
        type=TransactionType.CREDIT,
        category="FIRST",
        description="First",
        timestamp=datetime.utcnow() - timedelta(hours=2)
    )
    db_session.add(tx1)
    await db_session.flush()
    
    tx2 = Transaction(
        userId=sample_user.userId,
        sourceAccountId=sample_account.accountId,
        amount=Decimal("200.00"),
        type=TransactionType.CREDIT,
        category="SECOND",
        description="Second",
        timestamp=datetime.utcnow()
    )
    db_session.add(tx2)
    await db_session.flush()
    
    transactions = await transaction_repo.findByUserId(sample_user.userId)
    
    # Most recent should be first
    assert transactions[0].category == "SECOND"


@pytest.mark.asyncio
async def test_transaction_with_target_account(transaction_repo, sample_user, db_session):
    """Test transaction with both source and target accounts (transfer)."""
    # Create two accounts
    source = Account(
        userId=sample_user.userId,
        accountType=AccountType.SAVINGS,
        accountNumber="1111111111",
        balance=Decimal("1000.00")
    )
    target = Account(
        userId=sample_user.userId,
        accountType=AccountType.CHECKING,
        accountNumber="2222222222",
        balance=Decimal("500.00")
    )
    db_session.add(source)
    db_session.add(target)
    await db_session.flush()
    
    tx = Transaction(
        userId=sample_user.userId,
        sourceAccountId=source.accountId,
        targetAccountId=target.accountId,
        amount=Decimal("300.00"),
        type=TransactionType.TRANSFER,
        category="TRANSFER",
        description="Transfer between accounts"
    )
    
    saved_tx = await transaction_repo.save(tx)
    await db_session.flush()
    
    assert saved_tx.sourceAccountId == source.accountId
    assert saved_tx.targetAccountId == target.accountId
