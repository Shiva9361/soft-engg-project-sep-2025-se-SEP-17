"""
Test suite for the Cash Flow Forecasting API endpoints.
Tests cover:
- Historical cash flow data retrieval
- High-demand days identification
- Operational recommendations
- Cash flow forecast generation
- Authentication requirements
"""

import pytest
from datetime import date, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from fastapi import status
from decimal import Decimal

from app.main import app
from app.dependencies import get_cashflow_service
from app.endpoints.users import get_current_user
from app.models.user_model import User
from app.enums.user_enum import UserRole
from app.services.cashflow_service import CashFlowForecastingService


# ---------------------------------------------------------------------------
# Helpers & Fixtures
# ---------------------------------------------------------------------------

def mock_cashflow_data(branch_id: str, days: int = 5):
    """Generate mock historical cash flow data."""
    result = []
    base_date = date.today() - timedelta(days=days)
    for i in range(days):
        result.append({
            "dataId": f"DATA-{i+1}",
            "branchId": branch_id,
            "date": (base_date + timedelta(days=i)).isoformat(),
            "cashInflow": float(Decimal("50000.00") + Decimal(i * 1000)),
            "cashOutflow": float(Decimal("30000.00") + Decimal(i * 500)),
            "closingBalance": float(Decimal("100000.00") + Decimal(i * 500))
        })
    return result


def mock_forecast_data(branch_id: str, days: int = 7):
    """Generate mock forecast data."""
    result = []
    base_date = date.today()
    for i in range(days):
        result.append({
            "forecastId": f"FORECAST-{i+1}",
            "branchId": branch_id,
            "forecastDate": (base_date + timedelta(days=i)).isoformat(),
            "predictedDemand": float(Decimal("55000.00") + Decimal(i * 1200)),
            "confidence": 0.85 - (i * 0.02),
            "factors": ["Economic indicators", "Historical trends"],
            "recommendations": ["Monitor cash levels", "Adjust staffing"],
            "generatedAt": datetime.now().isoformat()
        })
    return result


@pytest.fixture
def mock_cashflow_service():
    svc = MagicMock(spec=CashFlowForecastingService)
    svc.getHistoricalData = AsyncMock()
    svc.identifyHighDemandPeriods = AsyncMock()
    svc.getRecommendations = AsyncMock()
    svc.generateForecast = AsyncMock()
    return svc


# Mock users
MOCK_CUSTOMER = User(userId=1, email="customer@test.com", role=UserRole.CUSTOMER, username="customer_user", createdAt=date.today())
MOCK_EMPLOYEE = User(userId=2, email="employee@test.com", role=UserRole.EMPLOYEE, username="employee_user", createdAt=date.today())


def override_get_current_user(user: User):
    async def _override():
        return user
    return _override


# ---------------------------------------------------------------------------
# Authentication Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_historical_data_requires_authentication(client):
    """Test that historical data endpoint requires authentication."""
    start = date.today() - timedelta(days=30)
    end = date.today()
    resp = await client.get(f"/cashflow/historical?branchId=IBM&start_date={start}&end_date={end}")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_high_demand_requires_authentication(client):
    """Test that high demand endpoint requires authentication."""
    resp = await client.get("/cashflow/high-demand?branchId=IBM")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_recommendations_requires_authentication(client):
    """Test that recommendations endpoint requires authentication."""
    resp = await client.get("/cashflow/recommendations?branchId=IBM")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_forecast_requires_authentication(client):
    """Test that forecast endpoint requires authentication."""
    resp = await client.post("/cashflow/forecast", json={
        "branchId": "IBM",
        "forecastStart": date.today().isoformat(),
        "forecastEnd": (date.today() + timedelta(days=7)).isoformat()
    })
    assert resp.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# Historical Data Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_historical_data_success(client, mock_cashflow_service):
    """Test successful retrieval of historical cash flow data."""
    app.dependency_overrides[get_cashflow_service] = lambda: mock_cashflow_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_cashflow_service.getHistoricalData.return_value = mock_cashflow_data("IBM", 5)
    
    start = date.today() - timedelta(days=30)
    end = date.today()
    resp = await client.get(f"/cashflow/historical?branchId=IBM&start_date={start}&end_date={end}")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 5
    assert "cashInflow" in data[0]
    assert "cashOutflow" in data[0]
    assert "closingBalance" in data[0]
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_historical_data_service_verification(client, mock_cashflow_service):
    """Test that historical data service is called with correct parameters."""
    app.dependency_overrides[get_cashflow_service] = lambda: mock_cashflow_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_EMPLOYEE)
    
    mock_cashflow_service.getHistoricalData.return_value = []
    
    start = date(2025, 11, 1)
    end = date(2025, 11, 25)
    resp = await client.get(f"/cashflow/historical?branchId=AAPL&start_date={start}&end_date={end}")
    
    assert resp.status_code == status.HTTP_200_OK
    mock_cashflow_service.getHistoricalData.assert_called_once_with("AAPL", start, end)
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# High Demand Days Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_high_demand_days_success(client, mock_cashflow_service):
    """Test successful retrieval of high-demand days."""
    app.dependency_overrides[get_cashflow_service] = lambda: mock_cashflow_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    high_demand_days = [
        date.today() - timedelta(days=3),
        date.today() - timedelta(days=7),
        date.today() - timedelta(days=14)
    ]
    mock_cashflow_service.identifyHighDemandPeriods.return_value = high_demand_days
    
    resp = await client.get("/cashflow/high-demand?branchId=IBM")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 3
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_high_demand_no_days_found(client, mock_cashflow_service):
    """Test high-demand days when none are found."""
    app.dependency_overrides[get_cashflow_service] = lambda: mock_cashflow_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_cashflow_service.identifyHighDemandPeriods.return_value = []
    
    resp = await client.get("/cashflow/high-demand?branchId=IBM")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 0
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Recommendations Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_recommendations_success(client, mock_cashflow_service):
    """Test successful retrieval of operational recommendations."""
    app.dependency_overrides[get_cashflow_service] = lambda: mock_cashflow_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_EMPLOYEE)
    
    mock_cashflow_service.getRecommendations.return_value = [
        "Increase staff on Fridays",
        "Monitor cash levels on month-end",
        "Consider extended hours during peak season"
    ]
    
    resp = await client.get("/cashflow/recommendations?branchId=IBM")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 3
    assert "Increase staff" in data[0]
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_recommendations_empty_list(client, mock_cashflow_service):
    """Test recommendations when no recommendations available."""
    app.dependency_overrides[get_cashflow_service] = lambda: mock_cashflow_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_cashflow_service.getRecommendations.return_value = []
    
    resp = await client.get("/cashflow/recommendations?branchId=XYZ")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 0
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Forecast Generation Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_generate_forecast_success(client, mock_cashflow_service):
    """Test successful cash flow forecast generation."""
    app.dependency_overrides[get_cashflow_service] = lambda: mock_cashflow_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    forecast_items = mock_forecast_data("IBM", 7)
    mock_cashflow_service.generateForecast.return_value = forecast_items
    
    start = date.today()
    end = date.today() + timedelta(days=7)
    resp = await client.post("/cashflow/forecast", json={
        "branchId": "IBM",
        "forecastStart": start.isoformat(),
        "forecastEnd": end.isoformat()
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert "items" in data
    assert "total" in data
    assert data["total"] == 7
    assert len(data["items"]) == 7
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_forecast_service_verification(client, mock_cashflow_service):
    """Test that forecast service is called with correct parameters."""
    app.dependency_overrides[get_cashflow_service] = lambda: mock_cashflow_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_EMPLOYEE)
    
    mock_cashflow_service.generateForecast.return_value = []
    
    start = date(2025, 12, 1)
    end = date(2025, 12, 15)
    resp = await client.post("/cashflow/forecast", json={
        "branchId": "AAPL",
        "forecastStart": start.isoformat(),
        "forecastEnd": end.isoformat()
    })
    
    assert resp.status_code == status.HTTP_200_OK
    mock_cashflow_service.generateForecast.assert_called_once_with("AAPL", start, end)
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_forecast_with_different_branches(client, mock_cashflow_service):
    """Test forecast generation for different branch IDs."""
    app.dependency_overrides[get_cashflow_service] = lambda: mock_cashflow_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_cashflow_service.generateForecast.return_value = mock_forecast_data("MSFT", 3)
    
    start = date.today()
    end = date.today() + timedelta(days=3)
    resp = await client.post("/cashflow/forecast", json={
        "branchId": "MSFT",
        "forecastStart": start.isoformat(),
        "forecastEnd": end.isoformat()
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["total"] == 3
    
    app.dependency_overrides.clear()
