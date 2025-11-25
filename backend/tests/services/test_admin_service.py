"""
Unit tests for AdminService.
Tests business logic for admin dashboard operations including:
- Dashboard metrics calculation
- User activity retrieval
- Report generation
"""

import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException, status
from datetime import datetime, timedelta
from decimal import Decimal

from app.services.admin_service import AdminService
from app.repository.user_repository import UserRepository
from app.repository.loan_repository import LoanRepository
from app.repository.transaction_repository import TransactionRepository
from app.repository.activity_log_repository import ActivityLogRepository
from app.repository.metrics_repository import MetricsRepository
from app.models.user_model import User, UserRole
from app.models.loan_model import LoanApplication
from app.models.transaction_model import Transaction
from app.models.admin_model import ActivityLog
from app.enums.loan_enum import LoanStatus, LoanType
from app.enums.transaction_enum import TransactionType
from app.schemas.admin_schema import DateRange


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_user_repo():
    return MagicMock(spec=UserRepository)


@pytest.fixture
def mock_loan_repo():
    return MagicMock(spec=LoanRepository)


@pytest.fixture
def mock_transaction_repo():
    return MagicMock(spec=TransactionRepository)


@pytest.fixture
def mock_activity_log_repo():
    return MagicMock(spec=ActivityLogRepository)


@pytest.fixture
def mock_metrics_repo():
    return MagicMock(spec=MetricsRepository)


@pytest.fixture
def admin_service(mock_user_repo, mock_loan_repo, mock_transaction_repo, 
                  mock_activity_log_repo, mock_metrics_repo):
    return AdminService(
        user_repo=mock_user_repo,
        loan_repo=mock_loan_repo,
        transaction_repo=mock_transaction_repo,
        activity_log_repo=mock_activity_log_repo,
        metrics_repo=mock_metrics_repo
    )


@pytest.fixture
def sample_users():
    return [
        User(userId=1, username="customer1", email="customer1@test.com", role=UserRole.CUSTOMER,
             passwordHash="hashed", createdAt=datetime.now()),
        User(userId=2, username="customer2", email="customer2@test.com", role=UserRole.CUSTOMER,
             passwordHash="hashed", createdAt=datetime.now()),
        User(userId=3, username="admin", email="admin@test.com", role=UserRole.ADMIN,
             passwordHash="hashed", createdAt=datetime.now()),
    ]


@pytest.fixture
def sample_loans():
    return [
        LoanApplication(applicationId=1, userId=1, loanType=LoanType.HOME, requestedAmount=Decimal("100000"),
             status=LoanStatus.APPROVED, tenure=240, purpose="Home purchase"),
        LoanApplication(applicationId=2, userId=2, loanType=LoanType.PERSONAL, requestedAmount=Decimal("50000"),
             status=LoanStatus.SUBMITTED, tenure=60, purpose="Personal use"),
        LoanApplication(applicationId=3, userId=1, loanType=LoanType.VEHICLE, requestedAmount=Decimal("200000"),
             status=LoanStatus.DISBURSED, tenure=84, purpose="Car purchase"),
    ]


@pytest.fixture
def sample_transactions():
    return [
        Transaction(transactionId=1, userId=1, sourceAccountId=1, type=TransactionType.CREDIT,
                   amount=Decimal("10000"), category="Deposit", timestamp=datetime.now(), description="Test deposit"),
        Transaction(transactionId=2, userId=2, sourceAccountId=2, type=TransactionType.DEBIT,
                   amount=Decimal("5000"), category="Withdrawal", timestamp=datetime.now(), description="Test withdrawal"),
        Transaction(transactionId=3, userId=1, sourceAccountId=1, type=TransactionType.CREDIT,
                   amount=Decimal("20000"), category="Deposit", timestamp=datetime.now(), description="Test deposit"),
    ]


@pytest.fixture
def sample_activity_logs():
    return [
        ActivityLog(logId=1, userId=1, action="LOGIN", resourceType="AUTH", timestamp=datetime.now(),
                   metaData={"details": "User logged in"}),
        ActivityLog(logId=2, userId=1, action="TRANSACTION", resourceType="TRANSACTION", timestamp=datetime.now(),
                   metaData={"details": "Created transaction"}),
    ]


# ---------------------------------------------------------------------------
# Dashboard Metrics Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_dashboard_metrics_success(admin_service, mock_user_repo, mock_loan_repo,
                                              mock_transaction_repo, sample_users, 
                                              sample_loans, sample_transactions):
    """Test successful dashboard metrics calculation."""
    mock_user_repo.get_all_users = AsyncMock(return_value=sample_users)
    mock_loan_repo.get_all_loans = AsyncMock(return_value=sample_loans)
    mock_transaction_repo.get_all_transactions = AsyncMock(return_value=sample_transactions)
    
    result = await admin_service.getDashboardMetrics()
    
    # Verify calculated metrics
    assert result.totalCustomers == 2  # 2 CUSTOMER role users
    assert result.active_loans == 2  # 2 loans with APPROVED or DISBURSED status
    assert result.totalTransactions == 3
    assert result.loanApplicationsCount == 3
    assert result.totalRevenue == Decimal("30000.00")  # Sum of CREDIT transactions
    assert result.systemHealth == "OK"


@pytest.mark.anyio
async def test_get_dashboard_metrics_no_data(admin_service, mock_user_repo, 
                                              mock_loan_repo, mock_transaction_repo):
    """Test dashboard metrics with no data."""
    mock_user_repo.get_all_users = AsyncMock(return_value=[])
    mock_loan_repo.get_all_loans = AsyncMock(return_value=[])
    mock_transaction_repo.get_all_transactions = AsyncMock(return_value=[])
    
    result = await admin_service.getDashboardMetrics()
    
    assert result.totalCustomers == 0
    assert result.active_loans == 0
    assert result.totalTransactions == 0
    assert result.loanApplicationsCount == 0
    assert result.totalRevenue == Decimal("0.00")


@pytest.mark.anyio
async def test_get_dashboard_metrics_only_admin_users(admin_service, mock_user_repo,
                                                       mock_loan_repo, mock_transaction_repo):
    """Test metrics calculation when only admin users exist."""
    admin_users = [
        User(userId=1, username="admin1", email="admin1@test.com", role=UserRole.ADMIN,
             passwordHash="hashed", createdAt=datetime.now()),
        User(userId=2, username="admin2", email="admin2@test.com", role=UserRole.ADMIN,
             passwordHash="hashed", createdAt=datetime.now()),
    ]
    mock_user_repo.get_all_users = AsyncMock(return_value=admin_users)
    mock_loan_repo.get_all_loans = AsyncMock(return_value=[])
    mock_transaction_repo.get_all_transactions = AsyncMock(return_value=[])
    
    result = await admin_service.getDashboardMetrics()
    
    assert result.totalCustomers == 0  # No customers
    assert result.activeUsers == 2  # All users counted as active


@pytest.mark.anyio
async def test_get_dashboard_metrics_pending_loans_excluded(admin_service, mock_user_repo,
                                                             mock_loan_repo, mock_transaction_repo):
    """Test that pending/rejected loans are not counted as active."""
    pending_loans = [
        LoanApplication(applicationId=1, userId=1, loanType=LoanType.HOME, requestedAmount=Decimal("100000"),
             status=LoanStatus.SUBMITTED, tenure=240, purpose="Home purchase"),
        LoanApplication(applicationId=2, userId=2, loanType=LoanType.PERSONAL, requestedAmount=Decimal("50000"),
             status=LoanStatus.REJECTED, tenure=60, purpose="Personal use"),
    ]
    mock_user_repo.get_all_users = AsyncMock(return_value=[])
    mock_loan_repo.get_all_loans = AsyncMock(return_value=pending_loans)
    mock_transaction_repo.get_all_transactions = AsyncMock(return_value=[])
    
    result = await admin_service.getDashboardMetrics()
    
    assert result.active_loans == 0


@pytest.mark.anyio
async def test_get_dashboard_metrics_revenue_calculation(admin_service, mock_user_repo,
                                                          mock_loan_repo, mock_transaction_repo):
    """Test revenue calculation includes only CREDIT transactions."""
    transactions = [
        Transaction(transactionId=1, userId=1, sourceAccountId=1, type=TransactionType.CREDIT,
                   amount=Decimal("15000"), category="Deposit", timestamp=datetime.now(), description="Test"),
        Transaction(transactionId=2, userId=2, sourceAccountId=2, type=TransactionType.DEBIT,
                   amount=Decimal("10000"), category="Withdrawal", timestamp=datetime.now(), description="Test"),
        Transaction(transactionId=3, userId=3, sourceAccountId=3, type=TransactionType.CREDIT,
                   amount=Decimal("25000"), category="Deposit", timestamp=datetime.now(), description="Test"),
    ]
    mock_user_repo.get_all_users = AsyncMock(return_value=[])
    mock_loan_repo.get_all_loans = AsyncMock(return_value=[])
    mock_transaction_repo.get_all_transactions = AsyncMock(return_value=transactions)
    
    result = await admin_service.getDashboardMetrics()
    
    assert result.totalRevenue == Decimal("40000.00")  # Only CREDIT transactions
    assert result.totalTransactions == 3  # All transactions counted


# ---------------------------------------------------------------------------
# User Activity Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_user_activity_success(admin_service, mock_activity_log_repo, sample_activity_logs):
    """Test successful user activity retrieval."""
    mock_activity_log_repo.findByUserId = AsyncMock(return_value=sample_activity_logs)
    
    result = await admin_service.getUserActivity("1")
    
    assert result == sample_activity_logs
    assert len(result) == 2
    mock_activity_log_repo.findByUserId.assert_called_once_with(1, None)


@pytest.mark.anyio
async def test_get_user_activity_with_date_range(admin_service, mock_activity_log_repo, sample_activity_logs):
    """Test user activity retrieval with date range filter."""
    date_range = DateRange(startDate=datetime.now() - timedelta(days=7), endDate=datetime.now())
    mock_activity_log_repo.findByUserId = AsyncMock(return_value=sample_activity_logs)
    
    result = await admin_service.getUserActivity("1", date_range)
    
    assert result == sample_activity_logs
    mock_activity_log_repo.findByUserId.assert_called_once_with(1, date_range)


@pytest.mark.anyio
async def test_get_user_activity_no_logs(admin_service, mock_activity_log_repo):
    """Test user activity retrieval when no logs exist."""
    mock_activity_log_repo.findByUserId = AsyncMock(return_value=[])
    
    result = await admin_service.getUserActivity("1")
    
    assert result == []


@pytest.mark.anyio
async def test_get_user_activity_invalid_user_id(admin_service):
    """Test user activity retrieval with invalid user ID format."""
    with pytest.raises(HTTPException) as exc_info:
        await admin_service.getUserActivity("invalid_id")
    
    assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
    assert "invalid user id format" in exc_info.value.detail.lower()


# ---------------------------------------------------------------------------
# Report Generation Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_generate_system_metrics_report(admin_service, mock_user_repo, mock_loan_repo,
                                               mock_transaction_repo, sample_users,
                                               sample_loans, sample_transactions):
    """Test system metrics report generation."""
    mock_user_repo.get_all_users = AsyncMock(return_value=sample_users)
    mock_loan_repo.get_all_loans = AsyncMock(return_value=sample_loans)
    mock_transaction_repo.get_all_transactions = AsyncMock(return_value=sample_transactions)
    
    parameters = {"format": "json"}
    result = await admin_service.generateReport("system_metrics", parameters)
    
    assert result.reportType == "system_metrics"
    assert result.format == "json"
    assert "metrics" in result.data
    assert "summary" in result.data
    assert result.data["summary"]["totalCustomers"] == 2
    assert result.data["summary"]["active_loans"] == 2


@pytest.mark.anyio
async def test_generate_user_activity_report(admin_service, mock_activity_log_repo, sample_activity_logs):
    """Test user activity report generation."""
    mock_activity_log_repo.findAll = AsyncMock(return_value=sample_activity_logs)
    
    parameters = {"format": "json"}
    result = await admin_service.generateReport("user_activity", parameters)
    
    assert result.reportType == "user_activity"
    assert result.format == "json"
    assert result.data["totalActivities"] == 2
    assert "activities" in result.data


@pytest.mark.anyio
async def test_generate_report_unknown_type(admin_service):
    """Test report generation with unknown report type."""
    parameters = {"format": "json"}
    result = await admin_service.generateReport("unknown_type", parameters)
    
    assert result.reportType == "unknown_type"
    assert "not implemented" in result.data["message"].lower()


@pytest.mark.anyio
async def test_generate_report_default_format(admin_service, mock_activity_log_repo):
    """Test report generation uses default format when not specified."""
    mock_activity_log_repo.findAll = AsyncMock(return_value=[])
    
    parameters = {}
    result = await admin_service.generateReport("user_activity", parameters)
    
    assert result.format == "json"


# ---------------------------------------------------------------------------
# Error Handling Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_dashboard_metrics_user_repo_error(admin_service, mock_user_repo):
    """Test dashboard metrics handles user repository errors."""
    mock_user_repo.get_all_users = AsyncMock(side_effect=Exception("Database error"))
    
    with pytest.raises(Exception) as exc_info:
        await admin_service.getDashboardMetrics()
    
    assert "Database error" in str(exc_info.value)


@pytest.mark.anyio
async def test_get_dashboard_metrics_loan_repo_error(admin_service, mock_user_repo, mock_loan_repo):
    """Test dashboard metrics handles loan repository errors."""
    mock_user_repo.get_all_users = AsyncMock(return_value=[])
    mock_loan_repo.get_all_loans = AsyncMock(side_effect=Exception("Connection failed"))
    
    with pytest.raises(Exception) as exc_info:
        await admin_service.getDashboardMetrics()
    
    assert "Connection failed" in str(exc_info.value)


@pytest.mark.anyio
async def test_get_user_activity_repo_error(admin_service, mock_activity_log_repo):
    """Test user activity retrieval handles repository errors."""
    mock_activity_log_repo.findByUserId = AsyncMock(side_effect=Exception("Query failed"))
    
    with pytest.raises(Exception) as exc_info:
        await admin_service.getUserActivity("1")
    
    assert "Query failed" in str(exc_info.value)


@pytest.mark.anyio
async def test_generate_report_repo_error(admin_service, mock_activity_log_repo):
    """Test report generation handles repository errors."""
    mock_activity_log_repo.findAll = AsyncMock(side_effect=Exception("Report generation failed"))
    
    with pytest.raises(Exception) as exc_info:
        await admin_service.generateReport("user_activity", {})
    
    assert "Report generation failed" in str(exc_info.value)
