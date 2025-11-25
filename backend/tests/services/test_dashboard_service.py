"""
Unit tests for DashboardService.
Tests business logic for customer dashboard data aggregation.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime
from decimal import Decimal

from app.services.dashboard_service import DashboardService
from app.repository.account_repository import AccountRepository
from app.repository.transaction_repository import TransactionRepository
from app.repository.loan_repository import LoanRepository
from app.repository.user_repository import UserRepository
from app.models.account_model import Account
from app.models.transaction_model import Transaction
from app.models.loan_model import LoanApplication
from app.models.user_model import User, UserRole
from app.enums.account_enum import AccountType, AccountStatus
from app.enums.transaction_enum import TransactionType
from app.enums.loan_enum import LoanType, LoanStatus


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_account_repo():
    return MagicMock(spec=AccountRepository)


@pytest.fixture
def mock_transaction_repo():
    return MagicMock(spec=TransactionRepository)


@pytest.fixture
def mock_loan_repo():
    return MagicMock(spec=LoanRepository)


@pytest.fixture
def mock_user_repo():
    return MagicMock(spec=UserRepository)


@pytest.fixture
def dashboard_service(mock_account_repo, mock_transaction_repo, mock_loan_repo, mock_user_repo):
    return DashboardService(mock_account_repo, mock_transaction_repo, mock_loan_repo, mock_user_repo)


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
def sample_accounts():
    return [
        Account(
            accountId=1,
            userId=1,
            accountNumber="ACC001",
            accountType=AccountType.SAVINGS,
            status=AccountStatus.ACTIVE,
            balance=Decimal("50000"),
            openedAt=datetime.now()
        ),
        Account(
            accountId=2,
            userId=1,
            accountNumber="ACC002",
            accountType=AccountType.CHECKING,
            status=AccountStatus.ACTIVE,
            balance=Decimal("25000"),
            openedAt=datetime.now()
        ),
    ]


@pytest.fixture
def sample_transactions():
    return [
        Transaction(
            transactionId=1,
            userId=1,
            sourceAccountId=1,
            type=TransactionType.CREDIT,
            amount=Decimal("10000"),
            category="Salary",
            timestamp=datetime.now(),
            description="Monthly salary"
        ),
        Transaction(
            transactionId=2,
            userId=1,
            sourceAccountId=1,
            type=TransactionType.DEBIT,
            amount=Decimal("5000"),
            category="Shopping",
            timestamp=datetime.now(),
            description="Purchase"
        ),
    ]


@pytest.fixture
def sample_loans():
    return [
        LoanApplication(
            applicationId=1,
            userId=1,
            loanType=LoanType.HOME,
            requestedAmount=Decimal("100000"),
            tenure=60,
            purpose="Home purchase",
            status=LoanStatus.SUBMITTED,
            appliedAt=datetime.now()
        ),
        LoanApplication(
            applicationId=2,
            userId=1,
            loanType=LoanType.PERSONAL,
            requestedAmount=Decimal("50000"),
            tenure=36,
            purpose="Personal use",
            status=LoanStatus.APPROVED,
            appliedAt=datetime.now()
        ),
    ]


# ---------------------------------------------------------------------------
# Dashboard Service Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_customer_dashboard_data_success(dashboard_service, mock_account_repo, mock_transaction_repo,
                                                    mock_loan_repo, mock_user_repo, sample_user, sample_accounts,
                                                    sample_transactions, sample_loans):
    """Test successful dashboard data retrieval."""
    mock_account_repo.findByUser = AsyncMock(return_value=sample_accounts)
    mock_transaction_repo.findByUserId = AsyncMock(return_value=sample_transactions)
    mock_loan_repo.findByUserId = AsyncMock(return_value=sample_loans)
    mock_user_repo.findById = AsyncMock(return_value=sample_user)
    
    result = await dashboard_service.get_customer_dashboard_data(1)
    
    assert result.name == "testuser"
    assert result.metrics.currentBalance == Decimal("75000")  # 50000 + 25000
    assert result.metrics.pendingLoansCount == 1  # Only SUBMITTED status
    assert result.metrics.recentTransactionsCount == 2
    assert len(result.recentTransactions) == 2
    assert result.primaryAccount is not None
    assert result.primaryAccount.accountNumber == "ACC001"


@pytest.mark.anyio
async def test_get_customer_dashboard_data_no_accounts(dashboard_service, mock_account_repo, mock_transaction_repo,
                                                        mock_loan_repo, mock_user_repo, sample_user):
    """Test dashboard data when user has no accounts."""
    mock_account_repo.findByUser = AsyncMock(return_value=[])
    mock_transaction_repo.findByUserId = AsyncMock(return_value=[])
    mock_loan_repo.findByUserId = AsyncMock(return_value=[])
    mock_user_repo.findById = AsyncMock(return_value=sample_user)
    
    result = await dashboard_service.get_customer_dashboard_data(1)
    
    assert result.metrics.currentBalance == 0
    assert result.primaryAccount is None
    assert len(result.recentTransactions) == 0


@pytest.mark.anyio
async def test_get_customer_dashboard_data_pending_loans_count(dashboard_service, mock_account_repo,
                                                                mock_transaction_repo, mock_loan_repo,
                                                                mock_user_repo, sample_user):
    """Test pending loans count calculation."""
    loans = [
        LoanApplication(applicationId=1, userId=1, loanType=LoanType.HOME, requestedAmount=Decimal("100000"),
                       tenure=60, purpose="Home", status=LoanStatus.SUBMITTED, appliedAt=datetime.now()),
        LoanApplication(applicationId=2, userId=1, loanType=LoanType.PERSONAL, requestedAmount=Decimal("50000"),
                       tenure=36, purpose="Personal", status=LoanStatus.UNDER_REVIEW, appliedAt=datetime.now()),
        LoanApplication(applicationId=3, userId=1, loanType=LoanType.VEHICLE, requestedAmount=Decimal("30000"),
                       tenure=24, purpose="Car", status=LoanStatus.APPROVED, appliedAt=datetime.now()),
    ]
    
    mock_account_repo.findByUser = AsyncMock(return_value=[])
    mock_transaction_repo.findByUserId = AsyncMock(return_value=[])
    mock_loan_repo.findByUserId = AsyncMock(return_value=loans)
    mock_user_repo.findById = AsyncMock(return_value=sample_user)
    
    result = await dashboard_service.get_customer_dashboard_data(1)
    
    assert result.metrics.pendingLoansCount == 2  # SUBMITTED and UNDER_REVIEW


@pytest.mark.anyio
async def test_get_customer_dashboard_data_balance_calculation(dashboard_service, mock_account_repo,
                                                                mock_transaction_repo, mock_loan_repo,
                                                                mock_user_repo, sample_user):
    """Test balance calculation across multiple accounts."""
    accounts = [
        Account(accountId=1, userId=1, accountNumber="ACC001", accountType=AccountType.SAVINGS,
               status=AccountStatus.ACTIVE, balance=Decimal("100000"), openedAt=datetime.now()),
        Account(accountId=2, userId=1, accountNumber="ACC002", accountType=AccountType.CHECKING,
               status=AccountStatus.ACTIVE, balance=Decimal("50000"), openedAt=datetime.now()),
        Account(accountId=3, userId=1, accountNumber="ACC003", accountType=AccountType.SAVINGS,
               status=AccountStatus.ACTIVE, balance=Decimal("25000"), openedAt=datetime.now()),
    ]
    
    mock_account_repo.findByUser = AsyncMock(return_value=accounts)
    mock_transaction_repo.findByUserId = AsyncMock(return_value=[])
    mock_loan_repo.findByUserId = AsyncMock(return_value=[])
    mock_user_repo.findById = AsyncMock(return_value=sample_user)
    
    result = await dashboard_service.get_customer_dashboard_data(1)
    
    assert result.metrics.currentBalance == Decimal("175000")


# ---------------------------------------------------------------------------
# Error Handling Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_customer_dashboard_data_repository_error(dashboard_service, mock_account_repo):
    """Test dashboard handles repository errors."""
    mock_account_repo.findByUser = AsyncMock(side_effect=Exception("Database error"))
    
    with pytest.raises(Exception) as exc_info:
        await dashboard_service.get_customer_dashboard_data(1)
    
    assert "Database error" in str(exc_info.value)
