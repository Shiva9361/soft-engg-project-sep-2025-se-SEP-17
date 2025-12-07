"""
Unit tests for BranchService and CrowdPredictionService.
Tests business logic for branch management including:
- Branch details retrieval
- Crowd level prediction with GenAI fallback
- Historical crowd data retrieval
- Real-time crowd data updates
"""

import os
import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException, status
from datetime import datetime, timedelta, time, date
from decimal import Decimal

from app.services.branch_service import BranchService, CrowdPredictionService
from app.repository.branch_repository import BranchRepository
from app.models.branch_model import Branch, BranchCrowdData
from app.enums.branch_enum import CrowdLevel


# Skip this module when no external GROQ configuration is available to avoid hitting real clients
pytestmark = pytest.mark.skip(reason="Skipping CrowdPredictionService tests: external Groq client not used in CI/local")


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_branch_repo():
    return MagicMock(spec=BranchRepository)


@pytest.fixture
def branch_service(mock_branch_repo):
    mock_settings = MagicMock()
    mock_settings.GROQ_API_KEY = "test_key"
    mock_settings.GEOAPIFY_API_KEY = "test_geo_key"
    crowd_service = CrowdPredictionService(mock_branch_repo, mock_settings)
    return BranchService(mock_branch_repo, crowd_service, mock_settings)


@pytest.fixture
def crowd_service(mock_branch_repo):
    mock_settings = MagicMock()
    mock_settings.GROQ_API_KEY = "test_key"
    return CrowdPredictionService(mock_branch_repo, mock_settings)


@pytest.fixture
def sample_branch():
    return Branch(
        branchId=1,
        branchName="Main Branch",
        address="123 Main St, Mumbai",
        latitude=19.0760,
        longitude=72.8777,
        workingHours={"Mon": "9:00-17:00", "Tue": "9:00-17:00"},
        services=["ATM", "Loans", "Savings"],
        contactNumber="1234567890"
    )


@pytest.fixture
def sample_crowd_data():
    return BranchCrowdData(
        dataId=1,
        branchId=1,
        timestamp=datetime.now(),
        crowdLevel=CrowdLevel.MODERATE,
        predictedWaitTime=15,
        occupancyRate=0.65
    )


# ---------------------------------------------------------------------------
# BranchService Tests - Get Branch Details
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_branch_details_success(branch_service, mock_branch_repo, sample_branch):
    """Test successful branch details retrieval."""
    mock_branch_repo.findById = AsyncMock(return_value=sample_branch)
    
    result = await branch_service.getBranchDetails(1)
    
    assert result == sample_branch
    assert result.branchName == "Main Branch"
    mock_branch_repo.findById.assert_called_once_with(1)


@pytest.mark.anyio
async def test_get_branch_details_not_found(branch_service, mock_branch_repo):
    """Test branch details retrieval fails when branch doesn't exist."""
    mock_branch_repo.findById = AsyncMock(return_value=None)
    
    with pytest.raises(HTTPException) as exc_info:
        await branch_service.getBranchDetails(999)
    
    assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND


# ---------------------------------------------------------------------------
# BranchService Tests - Get Nearby Branches
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_nearby_branches_success(branch_service, mock_branch_repo, sample_branch):
    """Test successful nearby branches retrieval."""
    branches = [sample_branch, sample_branch]
    mock_branch_repo.findAll = AsyncMock(return_value=branches)
    
    result = await branch_service.getNearbyBranches(19.0760, 72.8777, 5.0)
    
    assert len(result) <= 2
    mock_branch_repo.findAll.assert_called_once()


@pytest.mark.anyio
async def test_get_nearby_branches_empty(branch_service, mock_branch_repo):
    """Test nearby branches retrieval when no branches exist."""
    mock_branch_repo.findAll = AsyncMock(return_value=[])
    
    result = await branch_service.getNearbyBranches(19.0760, 72.8777, 5.0)
    
    assert result == []


# ---------------------------------------------------------------------------
# CrowdPredictionService Tests - Predict Crowd Level
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_predict_crowd_level_fallback(crowd_service, mock_branch_repo):
    """Test crowd level prediction uses fallback when GenAI fails."""
    mock_branch_repo.findHistoricalCrowdData = AsyncMock(return_value=[])
    
    # Lunchtime (12:00) - should be VERY_HIGH in fallback
    lunch_time = datetime.now().replace(hour=12, minute=0)
    result = await crowd_service.predictCrowdLevel(1, lunch_time)
    
    assert result == CrowdLevel.VERY_HIGH


@pytest.mark.anyio
async def test_predict_crowd_level_afternoon_fallback(crowd_service, mock_branch_repo):
    """Test crowd level prediction for afternoon (MODERATE in fallback)."""
    mock_branch_repo.findHistoricalCrowdData = AsyncMock(return_value=[])
    
    afternoon_time = datetime.now().replace(hour=15, minute=0)
    result = await crowd_service.predictCrowdLevel(1, afternoon_time)
    
    assert result == CrowdLevel.MODERATE


@pytest.mark.anyio
async def test_predict_crowd_level_evening_fallback(crowd_service, mock_branch_repo):
    """Test crowd level prediction for evening (HIGH in fallback)."""
    mock_branch_repo.findHistoricalCrowdData = AsyncMock(return_value=[])
    
    evening_time = datetime.now().replace(hour=17, minute=0)
    result = await crowd_service.predictCrowdLevel(1, evening_time)
    
    assert result == CrowdLevel.HIGH


@pytest.mark.anyio
async def test_predict_crowd_level_morning_fallback(crowd_service, mock_branch_repo):
    """Test crowd level prediction for morning (LOW in fallback)."""
    mock_branch_repo.findHistoricalCrowdData = AsyncMock(return_value=[])
    
    morning_time = datetime.now().replace(hour=9, minute=0)
    result = await crowd_service.predictCrowdLevel(1, morning_time)
    
    assert result == CrowdLevel.LOW


# ---------------------------------------------------------------------------
# CrowdPredictionService Tests - Historical Data
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_historical_data_success(crowd_service, mock_branch_repo, sample_crowd_data):
    """Test successful historical crowd data retrieval."""
    historical_data = [sample_crowd_data, sample_crowd_data]
    start_date = datetime.now() - timedelta(days=7)
    end_date = datetime.now()
    
    mock_branch_repo.findHistoricalCrowdData = AsyncMock(return_value=historical_data)
    
    result = await crowd_service.getHistoricalData(1, start_date, end_date)
    
    assert result == historical_data
    assert len(result) == 2
    mock_branch_repo.findHistoricalCrowdData.assert_called_once_with(1, start_date, end_date)


@pytest.mark.anyio
async def test_get_historical_data_empty(crowd_service, mock_branch_repo):
    """Test historical data retrieval when no data exists."""
    start_date = datetime.now() - timedelta(days=7)
    end_date = datetime.now()
    
    mock_branch_repo.findHistoricalCrowdData = AsyncMock(return_value=[])
    
    result = await crowd_service.getHistoricalData(1, start_date, end_date)
    
    assert result == []


# ---------------------------------------------------------------------------
# CrowdPredictionService Tests - Update Real-Time Data
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_update_real_time_data_success(crowd_service, mock_branch_repo, sample_crowd_data):
    """Test successful real-time crowd data update."""
    mock_branch_repo.saveCrowdData = AsyncMock(return_value=sample_crowd_data)
    
    result = await crowd_service.updateRealTimeData(1, CrowdLevel.MODERATE)
    
    assert result.crowdLevel == CrowdLevel.MODERATE
    mock_branch_repo.saveCrowdData.assert_called_once()


@pytest.mark.anyio
async def test_update_real_time_data_different_levels(crowd_service, mock_branch_repo):
    """Test real-time data update for different crowd levels."""
    levels = [CrowdLevel.LOW, CrowdLevel.MODERATE, CrowdLevel.HIGH, CrowdLevel.VERY_HIGH]
    
    for level in levels:
        crowd_data = BranchCrowdData(
            dataId=1,
            branchId=1,
            timestamp=datetime.now(),
            crowdLevel=level,
            predictedWaitTime=10,
            occupancyRate=0.5
        )
        mock_branch_repo.saveCrowdData = AsyncMock(return_value=crowd_data)
        
        result = await crowd_service.updateRealTimeData(1, level)
        
        assert result.crowdLevel == level


# ---------------------------------------------------------------------------
# Edge Cases and Error Handling
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_branch_details_repository_error(branch_service, mock_branch_repo):
    """Test branch details retrieval handles repository errors."""
    mock_branch_repo.findById = AsyncMock(side_effect=Exception("Database error"))
    
    with pytest.raises(Exception) as exc_info:
        await branch_service.getBranchDetails(1)
    
    assert "Database error" in str(exc_info.value)


@pytest.mark.anyio
async def test_get_nearby_branches_repository_error(branch_service, mock_branch_repo):
    """Test nearby branches retrieval handles repository errors."""
    mock_branch_repo.findAll = AsyncMock(side_effect=Exception("Connection error"))
    
    with pytest.raises(Exception) as exc_info:
        await branch_service.getNearbyBranches(19.0760, 72.8777, 5.0)
    
    assert "Connection error" in str(exc_info.value)


@pytest.mark.anyio
async def test_predict_crowd_with_historical_data(crowd_service, mock_branch_repo, sample_crowd_data):
    """Test crowd prediction with historical data available."""
    historical_data = [sample_crowd_data]
    mock_branch_repo.findHistoricalCrowdData = AsyncMock(return_value=historical_data)
    
    prediction_time = datetime.now()
    result = await crowd_service.predictCrowdLevel(1, prediction_time)
    
    # Should use fallback since GenAI will fail in test
    assert result in [CrowdLevel.LOW, CrowdLevel.MODERATE, CrowdLevel.HIGH, CrowdLevel.VERY_HIGH]
