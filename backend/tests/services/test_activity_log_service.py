"""
Unit tests for ActivityLogService.
Tests business logic for activity logging.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime

from app.services.activity_log_service import ActivityLogService
from app.repository.activity_log_repository import ActivityLogRepository
from app.models.admin_model import ActivityLog


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_activity_log_repo():
    return MagicMock(spec=ActivityLogRepository)


@pytest.fixture
def activity_log_service(mock_activity_log_repo):
    return ActivityLogService(mock_activity_log_repo)


# ---------------------------------------------------------------------------
# Activity Log Service Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_log_activity_success(activity_log_service, mock_activity_log_repo):
    """Test successful activity logging."""
    mock_activity_log_repo.save = AsyncMock()
    
    await activity_log_service.log_activity(
        user_id=1,
        action="LOGIN",
        resource_type="AUTH",
        resource_id="session_123",
        meta_data={"device": "Chrome"},
        ip_address="192.168.1.1"
    )
    
    mock_activity_log_repo.save.assert_called_once()
    saved_log = mock_activity_log_repo.save.call_args[0][0]
    assert saved_log.userId == 1
    assert saved_log.action == "LOGIN"
    assert saved_log.resourceType == "AUTH"
    assert saved_log.resourceId == "session_123"
    assert saved_log.ipAddress == "192.168.1.1"
    assert saved_log.metaData == {"device": "Chrome"}


@pytest.mark.anyio
async def test_log_activity_minimal_data(activity_log_service, mock_activity_log_repo):
    """Test activity logging with minimal required data."""
    mock_activity_log_repo.save = AsyncMock()
    
    await activity_log_service.log_activity(
        user_id=1,
        action="VIEW",
        resource_type="ACCOUNT"
    )
    
    mock_activity_log_repo.save.assert_called_once()
    saved_log = mock_activity_log_repo.save.call_args[0][0]
    assert saved_log.userId == 1
    assert saved_log.action == "VIEW"
    assert saved_log.resourceType == "ACCOUNT"
    assert saved_log.resourceId is None
    assert saved_log.ipAddress is None
    assert saved_log.metaData == {}


@pytest.mark.anyio
async def test_log_activity_with_metadata(activity_log_service, mock_activity_log_repo):
    """Test activity logging with complex metadata."""
    mock_activity_log_repo.save = AsyncMock()
    
    metadata = {
        "amount": "1000.00",
        "currency": "USD",
        "status": "SUCCESS",
        "transaction_id": "TX123"
    }
    
    await activity_log_service.log_activity(
        user_id=2,
        action="TRANSACTION",
        resource_type="TRANSFER",
        resource_id="TRF456",
        meta_data=metadata
    )
    
    mock_activity_log_repo.save.assert_called_once()
    saved_log = mock_activity_log_repo.save.call_args[0][0]
    assert saved_log.metaData == metadata


@pytest.mark.anyio
async def test_log_activity_different_actions(activity_log_service, mock_activity_log_repo):
    """Test logging different types of actions."""
    mock_activity_log_repo.save = AsyncMock()
    
    actions = ["CREATE", "UPDATE", "DELETE", "VIEW", "LOGIN", "LOGOUT"]
    
    for action in actions:
        await activity_log_service.log_activity(
            user_id=1,
            action=action,
            resource_type="TEST"
        )
    
    assert mock_activity_log_repo.save.call_count == len(actions)


# ---------------------------------------------------------------------------
# Error Handling Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_log_activity_repository_error(activity_log_service, mock_activity_log_repo):
    """Test activity logging handles repository errors."""
    mock_activity_log_repo.save = AsyncMock(side_effect=Exception("Database error"))
    
    with pytest.raises(Exception) as exc_info:
        await activity_log_service.log_activity(
            user_id=1,
            action="TEST",
            resource_type="ERROR"
        )
    
    assert "Database error" in str(exc_info.value)
