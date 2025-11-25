"""
Test suite for the Dashboard API endpoint.
Tests cover:
- Customer dashboard overview retrieval
- Authentication requirements
- Dashboard metrics and data aggregation
"""

import pytest
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock
from fastapi import status
from decimal import Decimal

from app.main import app
from app.dependencies import get_dashboard_service
from app.endpoints.users import get_current_user
from app.models.user_model import User
from app.enums.user_enum import UserRole
from app.services.dashboard_service import DashboardService


# ---------------------------------------------------------------------------
# Helpers & Fixtures
# ---------------------------------------------------------------------------

def mock_dashboard_response(user_id: int):
    return {
        "name": f"User {user_id}",
        "metrics": {
            "currentBalance": Decimal("15000.50"),
            "pendingLoansCount": 2,
            "recentTransactionsCount": 10,
            "rewardPoints": 850
        },
        "recentTransactions": [
            {
                "transactionId": 1,
                "userId": user_id,
                "amount": Decimal("500.00"),
                "type": "DEBIT",
                "timestamp": datetime.now(),
                "description": "ATM Withdrawal",
                "category": "Cash"
            },
            {
                "transactionId": 2,
                "userId": user_id,
                "amount": Decimal("1200.00"),
                "type": "CREDIT",
                "timestamp": datetime.now(),
                "description": "Salary Credit",
                "category": "Income"
            }
        ],
        "primaryAccount": {
            "accountId": 1,
            "userId": user_id,
            "accountNumber": "ACC-123456",
            "accountType": "SAVINGS",
            "balance": Decimal("15000.50"),
            "status": "ACTIVE",
            "openedAt": datetime.now()
        }
    }


@pytest.fixture
def mock_dashboard_service():
    svc = MagicMock(spec=DashboardService)
    svc.get_customer_dashboard_data = AsyncMock()
    return svc


# Mock users
MOCK_CUSTOMER = User(userId=1, email="customer@test.com", role=UserRole.CUSTOMER, username="customer_user", createdAt=datetime.now())
MOCK_ADMIN = User(userId=99, email="admin@test.com", role=UserRole.ADMIN, username="admin_user", createdAt=datetime.now())


def override_get_current_user(user: User):
    async def _override():
        return user
    return _override


# ---------------------------------------------------------------------------
# Authentication Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_dashboard_requires_authentication(client):
    """Test that dashboard endpoint requires authentication."""
    resp = await client.get("/dashboard/customer/overview")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# Dashboard Overview Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_customer_dashboard_success(client, mock_dashboard_service):
    """Test successful retrieval of customer dashboard data."""
    app.dependency_overrides[get_dashboard_service] = lambda: mock_dashboard_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_dashboard_service.get_customer_dashboard_data.return_value = mock_dashboard_response(1)
    
    resp = await client.get("/dashboard/customer/overview")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["name"] == "User 1"
    assert float(data["metrics"]["currentBalance"]) == 15000.50
    assert data["metrics"]["pendingLoansCount"] == 2
    assert data["metrics"]["recentTransactionsCount"] == 10
    assert data["metrics"]["rewardPoints"] == 850
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_dashboard_includes_recent_transactions(client, mock_dashboard_service):
    """Test that dashboard includes recent transactions."""
    app.dependency_overrides[get_dashboard_service] = lambda: mock_dashboard_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_dashboard_service.get_customer_dashboard_data.return_value = mock_dashboard_response(1)
    
    resp = await client.get("/dashboard/customer/overview")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data["recentTransactions"]) == 2
    assert data["recentTransactions"][0]["type"] == "DEBIT"
    assert float(data["recentTransactions"][0]["amount"]) == 500.00
    assert data["recentTransactions"][1]["type"] == "CREDIT"
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_dashboard_includes_primary_account(client, mock_dashboard_service):
    """Test that dashboard includes primary account details."""
    app.dependency_overrides[get_dashboard_service] = lambda: mock_dashboard_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_dashboard_service.get_customer_dashboard_data.return_value = mock_dashboard_response(1)
    
    resp = await client.get("/dashboard/customer/overview")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert "primaryAccount" in data
    assert data["primaryAccount"]["accountNumber"] == "ACC-123456"
    assert data["primaryAccount"]["accountType"] == "SAVINGS"
    assert float(data["primaryAccount"]["balance"]) == 15000.50
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_dashboard_service_called_with_user_id(client, mock_dashboard_service):
    """Test that dashboard service is called with correct user ID."""
    app.dependency_overrides[get_dashboard_service] = lambda: mock_dashboard_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_dashboard_service.get_customer_dashboard_data.return_value = mock_dashboard_response(1)
    
    resp = await client.get("/dashboard/customer/overview")
    
    assert resp.status_code == status.HTTP_200_OK
    mock_dashboard_service.get_customer_dashboard_data.assert_called_once_with(1)
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_admin_can_access_dashboard(client, mock_dashboard_service):
    """Test that admin users can also access dashboard."""
    app.dependency_overrides[get_dashboard_service] = lambda: mock_dashboard_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    
    mock_dashboard_service.get_customer_dashboard_data.return_value = mock_dashboard_response(99)
    
    resp = await client.get("/dashboard/customer/overview")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["name"] == "User 99"
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_dashboard_with_no_transactions(client, mock_dashboard_service):
    """Test dashboard when user has no recent transactions."""
    app.dependency_overrides[get_dashboard_service] = lambda: mock_dashboard_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    dashboard_data = mock_dashboard_response(1)
    dashboard_data["recentTransactions"] = []
    dashboard_data["metrics"]["recentTransactionsCount"] = 0
    mock_dashboard_service.get_customer_dashboard_data.return_value = dashboard_data
    
    resp = await client.get("/dashboard/customer/overview")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["metrics"]["recentTransactionsCount"] == 0
    assert len(data["recentTransactions"]) == 0
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_dashboard_with_no_primary_account(client, mock_dashboard_service):
    """Test dashboard when user has no primary account."""
    app.dependency_overrides[get_dashboard_service] = lambda: mock_dashboard_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    dashboard_data = mock_dashboard_response(1)
    dashboard_data["primaryAccount"] = None
    mock_dashboard_service.get_customer_dashboard_data.return_value = dashboard_data
    
    resp = await client.get("/dashboard/customer/overview")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["primaryAccount"] is None
    
    app.dependency_overrides.clear()
