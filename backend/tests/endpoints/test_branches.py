"""
Test suite for the Branches API endpoints.
Tests cover:
- Finding nearby branches
- Branch details retrieval
- Optimal visit time prediction
- Crowd data updates
- Authorization checks
"""

import pytest
from datetime import datetime, date, time
from unittest.mock import AsyncMock, MagicMock
from fastapi import status, HTTPException

from app.main import app
from app.dependencies import get_branch_service, get_crowd_prediction_service
from app.endpoints.users import get_current_user
from app.models.user_model import User
from app.enums.user_enum import UserRole
from app.enums.branch_enum import CrowdLevel
from app.services.branch_service import BranchService, CrowdPredictionService


# ---------------------------------------------------------------------------
# Helpers & Fixtures
# ---------------------------------------------------------------------------

def mock_branch_response(branch_id: int, branch_name: str = "Main Branch", 
                        latitude: float = 12.9716, longitude: float = 77.5946,
                        distance: float = None):
    return {
        "branchId": branch_id,
        "branchName": branch_name,
        "address": "123 Main St, City",
        "latitude": latitude,
        "longitude": longitude,
        "workingHours": {"Mon": "9:00-17:00", "Tue": "9:00-17:00"},
        "services": ["ATM", "Loans", "Deposits"],
        "contactNumber": "+91-1234567890",
        "branch_distance": distance,
        "currentCrowd": None
    }


def mock_branch_with_crowd(branch_id: int, crowd_level: str = "LOW", wait_time: int = 5):
    branch = mock_branch_response(branch_id)
    branch["currentCrowd"] = {
        "dataId": 1,
        "branchId": branch_id,
        "crowdLevel": crowd_level,
        "predictedWaitTime": wait_time,
        "occupancyRate": 0.3,
        "timestamp": datetime.now()
    }
    return branch


@pytest.fixture
def mock_branch_service():
    svc = MagicMock(spec=BranchService)
    svc.getNearbyBranches = AsyncMock()
    svc.getBranchDetails = AsyncMock()
    svc.getOptimalVisitTime = AsyncMock()
    return svc


@pytest.fixture
def mock_crowd_service():
    svc = MagicMock(spec=CrowdPredictionService)
    svc.updateRealTimeData = AsyncMock()
    return svc


# Mock users
MOCK_ADMIN = User(userId=1, email="admin@test.com", role=UserRole.ADMIN, username="admin_user", createdAt=datetime.now())
MOCK_EMPLOYEE = User(userId=99, email="emp@test.com", role=UserRole.EMPLOYEE, username="emp_user", createdAt=datetime.now())
MOCK_CUSTOMER = User(userId=2, email="cust@test.com", role=UserRole.CUSTOMER, username="cust_user", createdAt=datetime.now())


def override_get_current_user(user: User):
    async def _override():
        return user
    return _override


# ---------------------------------------------------------------------------
# Authentication Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_nearby_branches_requires_authentication(client):
    """Test that nearby branches endpoint requires authentication."""
    resp = await client.get("/branches/nearby?latitude=12.9716&longitude=77.5946")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_get_branch_details_requires_authentication(client):
    """Test that branch details endpoint requires authentication."""
    resp = await client.get("/branches/1")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_get_optimal_time_requires_authentication(client):
    """Test that optimal time endpoint requires authentication."""
    resp = await client.get("/branches/1/optimal-time")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_update_crowd_requires_authentication(client):
    """Test that crowd update endpoint requires authentication."""
    resp = await client.post("/branches/1/crowd?crowd_level=LOW")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# Nearby Branches Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_nearby_branches_success(client, mock_branch_service):
    """Test successful retrieval of nearby branches."""
    app.dependency_overrides[get_branch_service] = lambda: mock_branch_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_branch_service.getNearbyBranches.return_value = [
        mock_branch_response(1, "Branch A", distance=1.2),
        mock_branch_response(2, "Branch B", distance=3.5)
    ]
    
    resp = await client.get("/branches/nearby?latitude=12.9716&longitude=77.5946&radius_km=5.0")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 2
    assert data[0]["branchName"] == "Branch A"
    assert data[0]["branch_distance"] == 1.2
    mock_branch_service.getNearbyBranches.assert_called_once_with(12.9716, 77.5946, 5.0)
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_nearby_branches_empty_result(client, mock_branch_service):
    """Test nearby branches returns empty list when none found."""
    app.dependency_overrides[get_branch_service] = lambda: mock_branch_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_branch_service.getNearbyBranches.return_value = []
    
    resp = await client.get("/branches/nearby?latitude=0.0&longitude=0.0&radius_km=1.0")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 0
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_nearby_branches_with_default_radius(client, mock_branch_service):
    """Test nearby branches uses default radius when not specified."""
    app.dependency_overrides[get_branch_service] = lambda: mock_branch_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_branch_service.getNearbyBranches.return_value = [mock_branch_response(1)]
    
    resp = await client.get("/branches/nearby?latitude=12.9716&longitude=77.5946")
    
    assert resp.status_code == status.HTTP_200_OK
    mock_branch_service.getNearbyBranches.assert_called_once_with(12.9716, 77.5946, 5.0)
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_nearby_branches_missing_coordinates(client, mock_branch_service):
    """Test nearby branches returns 422 when coordinates missing."""
    app.dependency_overrides[get_branch_service] = lambda: mock_branch_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    resp = await client.get("/branches/nearby")
    
    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Branch Details Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_branch_details_success(client, mock_branch_service):
    """Test successful retrieval of branch details."""
    app.dependency_overrides[get_branch_service] = lambda: mock_branch_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_branch_service.getBranchDetails.return_value = mock_branch_with_crowd(1, "MODERATE", 15)
    
    resp = await client.get("/branches/1")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["branchId"] == 1
    assert data["currentCrowd"]["crowdLevel"] == "MODERATE"
    assert data["currentCrowd"]["predictedWaitTime"] == 15
    mock_branch_service.getBranchDetails.assert_called_once_with(1)
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_branch_details_not_found(client, mock_branch_service):
    """Test branch details returns 404 when branch doesn't exist."""
    app.dependency_overrides[get_branch_service] = lambda: mock_branch_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_branch_service.getBranchDetails.side_effect = HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Branch not found"
    )
    
    resp = await client.get("/branches/999")
    
    assert resp.status_code == status.HTTP_404_NOT_FOUND
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Optimal Visit Time Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_optimal_visit_time_success(client, mock_branch_service):
    """Test successful retrieval of optimal visit time."""
    app.dependency_overrides[get_branch_service] = lambda: mock_branch_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_branch_service.getOptimalVisitTime.return_value = (
        time(10, 0),  # start_time
        time(11, 0),  # end_time
        5             # wait_time in minutes
    )
    
    resp = await client.get("/branches/1/optimal-time")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert "start_time" in data
    assert "end_time" in data
    assert data["predicted_wait_minutes"] == 5
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_optimal_visit_time_with_date(client, mock_branch_service):
    """Test optimal visit time with specific date."""
    app.dependency_overrides[get_branch_service] = lambda: mock_branch_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_branch_service.getOptimalVisitTime.return_value = (time(14, 0), time(15, 0), 8)
    
    visit_date = "2025-11-26"
    resp = await client.get(f"/branches/1/optimal-time?visit_date={visit_date}")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["predicted_wait_minutes"] == 8
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_optimal_visit_time_branch_not_found(client, mock_branch_service):
    """Test optimal time returns 404 for non-existent branch."""
    app.dependency_overrides[get_branch_service] = lambda: mock_branch_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_branch_service.getOptimalVisitTime.side_effect = HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Branch not found"
    )
    
    resp = await client.get("/branches/999/optimal-time")
    
    assert resp.status_code == status.HTTP_404_NOT_FOUND
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Crowd Data Update Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_update_crowd_data_success(client, mock_crowd_service):
    """Test successful crowd data update."""
    app.dependency_overrides[get_crowd_prediction_service] = lambda: mock_crowd_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_EMPLOYEE)
    
    mock_crowd_service.updateRealTimeData.return_value = None
    
    resp = await client.post("/branches/1/crowd?crowd_level=MODERATE")
    
    assert resp.status_code == status.HTTP_201_CREATED
    data = resp.json()
    assert "message" in data
    assert "branch 1" in data["message"]
    mock_crowd_service.updateRealTimeData.assert_called_once()
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_update_crowd_data_by_admin(client, mock_crowd_service):
    """Test admin can update crowd data."""
    app.dependency_overrides[get_crowd_prediction_service] = lambda: mock_crowd_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    
    mock_crowd_service.updateRealTimeData.return_value = None
    
    resp = await client.post("/branches/1/crowd?crowd_level=HIGH")
    
    assert resp.status_code == status.HTTP_201_CREATED
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_update_crowd_data_invalid_level(client, mock_crowd_service):
    """Test crowd update with invalid crowd level returns 422."""
    app.dependency_overrides[get_crowd_prediction_service] = lambda: mock_crowd_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_EMPLOYEE)
    
    resp = await client.post("/branches/1/crowd?crowd_level=INVALID")
    
    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_update_crowd_data_service_verification(client, mock_crowd_service):
    """Test crowd update service is called with correct parameters."""
    app.dependency_overrides[get_crowd_prediction_service] = lambda: mock_crowd_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_EMPLOYEE)
    
    mock_crowd_service.updateRealTimeData.return_value = None
    
    resp = await client.post("/branches/5/crowd?crowd_level=LOW")
    
    assert resp.status_code == status.HTTP_201_CREATED
    # Verify service was called with branch_id=5 and CrowdLevel.LOW
    call_args = mock_crowd_service.updateRealTimeData.call_args
    assert call_args[0][0] == 5  # branch_id
    assert call_args[0][1] == CrowdLevel.LOW  # crowd_level
    
    app.dependency_overrides.clear()
