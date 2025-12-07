"""
Test suite for the Admin API endpoints.
Tests cover:
- Dashboard metrics retrieval
- User activity logs
- Report generation
- Employee management (add, list, update)
- Admin-only authorization
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from fastapi import status, HTTPException
from decimal import Decimal

from app.main import app
from app.dependencies import get_admin_service, get_user_service
from app.endpoints.users import get_current_user, get_current_admin
from app.models.user_model import User
from app.enums.user_enum import UserRole
from app.services.admin_service import AdminService
from app.services.user_service import UserService
from app.schemas.user_schema import UserResponse


# ---------------------------------------------------------------------------
# Helpers & Fixtures
# ---------------------------------------------------------------------------

def mock_dashboard_metrics():
    return {
        "metricsId": "METRIC-123",
        "timestamp": datetime.now(),
        "activeUsers": 456,
        "totalTransactions": 8901,
        "loanApplicationsCount": 567,
        "systemHealth": "Good",
        "totalRevenue": Decimal("1500000.00"),
        "totalCustomers": 1234,
        "active_loans": 567
    }


def mock_activity_log(log_id: int, user_id: int, action: str = "LOGIN"):
    return {
        "logId": log_id,
        "userId": user_id,
        "action": action,
        "resourceType": "USER",
        "resourceId": str(user_id),
        "timestamp": datetime.now(),
        "ipAddress": "192.168.1.1",
        "metaData": {"browser": "Chrome"}
    }


def mock_report_response(report_type: str = "Monthly"):
    return {
        "reportId": "REP-12345",
        "reportType": report_type,
        "generatedAt": datetime.now(),
        "data": {"summary": "Total revenue for month: $50,000"},
        "format": "json"
    }


def mock_user_response(user_id: int, role: UserRole = UserRole.EMPLOYEE):
    return UserResponse(
        userId=user_id,
        username=f"user_{user_id}",
        email=f"user{user_id}@test.com",
        role=role,
        createdAt=datetime.now(),
        lastLogin=None
    )


@pytest.fixture
def mock_admin_service():
    svc = MagicMock(spec=AdminService)
    svc.getDashboardMetrics = AsyncMock()
    svc.getUserActivity = AsyncMock()
    svc.generateReport = AsyncMock()
    return svc


@pytest.fixture
def mock_user_service_admin():
    svc = MagicMock(spec=UserService)
    svc.createUser = AsyncMock()
    svc.get_employees = AsyncMock()
    svc.updateUser = AsyncMock()
    return svc


# Mock users
MOCK_ADMIN = User(userId=1, email="admin@test.com", role=UserRole.ADMIN, username="admin_user", createdAt=datetime.now())
MOCK_CUSTOMER = User(userId=2, email="customer@test.com", role=UserRole.CUSTOMER, username="cust_user", createdAt=datetime.now())


def override_get_current_user(user: User):
    async def _override():
        return user
    return _override


def override_get_current_admin(user: User):
    async def _override():
        if user.role != UserRole.ADMIN:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
        return user
    return _override


# ---------------------------------------------------------------------------
# Authorization Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_dashboard_metrics_requires_admin(client):
    """Test that dashboard metrics endpoint requires admin authentication."""
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    app.dependency_overrides[get_current_admin] = override_get_current_admin(MOCK_CUSTOMER)
    
    resp = await client.get("/admin/dashboard/metrics")
    
    assert resp.status_code == status.HTTP_403_FORBIDDEN
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_user_activity_requires_admin(client):
    """Test that user activity endpoint requires admin authentication."""
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    app.dependency_overrides[get_current_admin] = override_get_current_admin(MOCK_CUSTOMER)
    
    resp = await client.get("/admin/users/123/activity")
    
    assert resp.status_code == status.HTTP_403_FORBIDDEN
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_generate_report_requires_admin(client):
    """Test that generate report endpoint requires admin authentication."""
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    app.dependency_overrides[get_current_admin] = override_get_current_admin(MOCK_CUSTOMER)
    
    resp = await client.post("/admin/reports/generate", json={
        "reportType": "Monthly",
        "parameters": {}
    })
    
    assert resp.status_code == status.HTTP_403_FORBIDDEN
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_add_employee_requires_admin(client):
    """Test that add employee endpoint requires admin authentication."""
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    app.dependency_overrides[get_current_admin] = override_get_current_admin(MOCK_CUSTOMER)
    
    resp = await client.post("/admin/", json={
        "username": "new_emp",
        "email": "emp@test.com",
        "password": "SecurePass123",
        "role": "EMPLOYEE"
    })
    
    assert resp.status_code == status.HTTP_403_FORBIDDEN
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Dashboard Metrics Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_dashboard_metrics_success(client, mock_admin_service):
    """Test successful retrieval of dashboard metrics."""
    app.dependency_overrides[get_admin_service] = lambda: mock_admin_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    app.dependency_overrides[get_current_admin] = override_get_current_admin(MOCK_ADMIN)
    
    mock_admin_service.getDashboardMetrics.return_value = mock_dashboard_metrics()
    
    resp = await client.get("/admin/dashboard/metrics")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["totalCustomers"] == 1234
    assert data["active_loans"] == 567
    assert data["activeUsers"] == 456
    assert data["systemHealth"] == "Good"
    assert float(data["totalRevenue"]) == 1500000.00
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_dashboard_metrics_with_date_range(client, mock_admin_service):
    """Test dashboard metrics with custom date range."""
    app.dependency_overrides[get_admin_service] = lambda: mock_admin_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    app.dependency_overrides[get_current_admin] = override_get_current_admin(MOCK_ADMIN)
    
    mock_admin_service.getDashboardMetrics.return_value = mock_dashboard_metrics()
    
    start = datetime.now() - timedelta(days=30)
    end = datetime.now()
    resp = await client.get(f"/admin/dashboard/metrics?startDate={start.isoformat()}&endDate={end.isoformat()}")
    
    assert resp.status_code == status.HTTP_200_OK
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# User Activity Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_user_activity_success(client, mock_admin_service):
    """Test successful retrieval of user activity logs."""
    app.dependency_overrides[get_admin_service] = lambda: mock_admin_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    app.dependency_overrides[get_current_admin] = override_get_current_admin(MOCK_ADMIN)
    
    mock_admin_service.getUserActivity.return_value = [
        mock_activity_log(1, 2, "LOGIN"),
        mock_activity_log(2, 2, "CREATE_ACCOUNT")
    ]
    
    resp = await client.get("/admin/users/2/activity")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 2
    assert data[0]["action"] == "LOGIN"
    assert data[1]["action"] == "CREATE_ACCOUNT"
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_user_activity_with_date_range(client, mock_admin_service):
    """Test user activity with date range filter."""
    app.dependency_overrides[get_admin_service] = lambda: mock_admin_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    app.dependency_overrides[get_current_admin] = override_get_current_admin(MOCK_ADMIN)
    
    mock_admin_service.getUserActivity.return_value = [mock_activity_log(1, 5)]
    
    start = datetime.now() - timedelta(days=7)
    end = datetime.now()
    resp = await client.get(f"/admin/users/5/activity?startDate={start.isoformat()}&endDate={end.isoformat()}")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 1
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Report Generation Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_generate_report_success(client, mock_admin_service):
    """Test successful report generation."""
    app.dependency_overrides[get_admin_service] = lambda: mock_admin_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    app.dependency_overrides[get_current_admin] = override_get_current_admin(MOCK_ADMIN)
    
    mock_admin_service.generateReport.return_value = mock_report_response("Monthly")
    
    resp = await client.post("/admin/reports/generate", json={
        "reportType": "Monthly",
        "parameters": {"month": 11, "year": 2025}
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["reportType"] == "Monthly"
    assert "reportId" in data
    assert data["format"] == "json"
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_generate_quarterly_report(client, mock_admin_service):
    """Test quarterly report generation."""
    app.dependency_overrides[get_admin_service] = lambda: mock_admin_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    app.dependency_overrides[get_current_admin] = override_get_current_admin(MOCK_ADMIN)
    
    mock_admin_service.generateReport.return_value = mock_report_response("Quarterly")
    
    resp = await client.post("/admin/reports/generate", json={
        "reportType": "Quarterly",
        "parameters": {"quarter": 4}
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["reportType"] == "Quarterly"
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Employee Management Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_add_employee_success(client, mock_user_service_admin):
    """Test successful employee addition."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service_admin
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    app.dependency_overrides[get_current_admin] = override_get_current_admin(MOCK_ADMIN)
    
    mock_user_service_admin.createUser.return_value = mock_user_response(10, UserRole.EMPLOYEE)
    
    resp = await client.post("/admin/", json={
        "username": "new_employee",
        "email": "employee@test.com",
        "password": "SecurePass123",
        "role": "EMPLOYEE"
    })
    
    assert resp.status_code == status.HTTP_201_CREATED
    data = resp.json()
    assert data["role"] == "EMPLOYEE"
    assert data["userId"] == 10
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_add_branch_officer(client, mock_user_service_admin):
    """Test adding a branch officer."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service_admin
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    app.dependency_overrides[get_current_admin] = override_get_current_admin(MOCK_ADMIN)
    
    mock_user_service_admin.createUser.return_value = mock_user_response(11, UserRole.BRANCH_OFFICER)
    
    resp = await client.post("/admin/", json={
        "username": "branch_officer",
        "email": "officer@test.com",
        "password": "SecurePass123",
        "role": "BRANCH_OFFICER"
    })
    
    assert resp.status_code == status.HTTP_201_CREATED
    data = resp.json()
    assert data["role"] == "BRANCH_OFFICER"
    assert data["userId"] == 11
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_employee_list_success(client, mock_user_service_admin):
    """Test successful retrieval of employee list."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service_admin
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    app.dependency_overrides[get_current_admin] = override_get_current_admin(MOCK_ADMIN)
    
    mock_user_service_admin.get_employees.return_value = [
        mock_user_response(1, UserRole.ADMIN),
        mock_user_response(2, UserRole.EMPLOYEE),
        mock_user_response(3, UserRole.BRANCH_OFFICER)
    ]
    
    resp = await client.get("/admin/list")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 3
    assert data[0]["role"] == "ADMIN"
    assert data[1]["role"] == "EMPLOYEE"
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_employee_list_with_pagination(client, mock_user_service_admin):
    """Test employee list with pagination."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service_admin
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    app.dependency_overrides[get_current_admin] = override_get_current_admin(MOCK_ADMIN)
    
    mock_user_service_admin.get_employees.return_value = [mock_user_response(i) for i in range(10)]
    
    resp = await client.get("/admin/list?skip=0&limit=10")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 10
    mock_user_service_admin.get_employees.assert_called_once_with(skip=0, limit=10)
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_update_employee_success(client, mock_user_service_admin):
    """Test successful employee update."""
    app.dependency_overrides[get_user_service] = lambda: mock_user_service_admin
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    app.dependency_overrides[get_current_admin] = override_get_current_admin(MOCK_ADMIN)
    
    updated_user = mock_user_response(5, UserRole.EMPLOYEE)
    updated_user_dict = updated_user.model_dump()
    updated_user_dict["username"] = "updated_name"
    updated_user = UserResponse(**updated_user_dict)
    mock_user_service_admin.updateUser.return_value = updated_user
    
    resp = await client.patch("/admin/5", json={"username": "updated_name"})
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["username"] == "updated_name"
    
    app.dependency_overrides.clear()
