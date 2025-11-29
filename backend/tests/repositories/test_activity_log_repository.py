"""
Unit tests for ActivityLogRepository.
Tests database operations for activity logging.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta

from app.repository.activity_log_repository import ActivityLogRepository
from app.models.admin_model import ActivityLog
from app.models.user_model import User
from app.schemas.admin_schema import DateRange
from app.enums.user_enum import UserRole


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
async def activity_log_repo(db_session: AsyncSession):
    return ActivityLogRepository(db_session)


@pytest.fixture
async def sample_user(db_session: AsyncSession):
    user = User(
        username="loguser",
        email="loguser@example.com",
        passwordHash="hashed_pass",
        role=UserRole.CUSTOMER
    )
    db_session.add(user)
    await db_session.flush()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def sample_activity_log(db_session: AsyncSession, sample_user: User):
    log = ActivityLog(
        userId=sample_user.userId,
        action="CREATE",
        resourceType="ACCOUNT",
        resourceId="123",
        ipAddress="192.168.1.1",
        metaData={"key": "value"}
    )
    db_session.add(log)
    await db_session.flush()
    await db_session.refresh(log)
    return log


# ---------------------------------------------------------------------------
# Activity Log Repository Tests
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_save_with_full_data(activity_log_repo, sample_user, db_session):
    """Test saving activity log with all fields."""
    log = ActivityLog(
        userId=sample_user.userId,
        action="UPDATE",
        resourceType="USER",
        resourceId="456",
        ipAddress="10.0.0.1",
        metaData={"field": "username", "oldValue": "old", "newValue": "new"}
    )
    
    await activity_log_repo.save(log)
    
    # Verify the log was saved
    result = await activity_log_repo.findByUserId(sample_user.userId)
    saved_log = result[0]
    
    assert saved_log.logId is not None
    assert saved_log.action == "UPDATE"
    assert saved_log.resourceType == "USER"
    assert saved_log.ipAddress == "10.0.0.1"
    assert saved_log.metaData["field"] == "username"


@pytest.mark.asyncio
async def test_save_with_minimal_data(activity_log_repo, sample_user, db_session):
    """Test saving activity log with only required fields."""
    log = ActivityLog(
        userId=sample_user.userId,
        action="LOGIN",
        resourceType="SESSION",
        resourceId=None,
        ipAddress=None
    )
    
    await activity_log_repo.save(log)
    
    # Verify the log was saved
    result = await activity_log_repo.findByUserId(sample_user.userId)
    saved_log = result[0]
    
    assert saved_log.logId is not None
    assert saved_log.action == "LOGIN"


@pytest.mark.asyncio
async def test_find_by_user_id(activity_log_repo, sample_user, db_session):
    """Test finding activity logs by user ID."""
    # Create multiple logs
    for i in range(3):
        log = ActivityLog(
            userId=sample_user.userId,
            action=f"ACTION_{i}",
            resourceType="TEST",
            resourceId=str(i),
            ipAddress="127.0.0.1"
        )
        db_session.add(log)
    await db_session.flush()
    
    logs = await activity_log_repo.findByUserId(sample_user.userId)
    
    assert len(logs) >= 3


@pytest.mark.asyncio
async def test_find_by_user_id_with_date_range(activity_log_repo, sample_user, db_session):
    """Test finding logs with date range filter."""
    # Create old log
    old_log = ActivityLog(
        userId=sample_user.userId,
        action="OLD_ACTION",
        resourceType="TEST",
        resourceId="old",
        timestamp=datetime.utcnow() - timedelta(days=10)
    )
    db_session.add(old_log)
    
    # Create recent log
    recent_log = ActivityLog(
        userId=sample_user.userId,
        action="RECENT_ACTION",
        resourceType="TEST",
        resourceId="recent",
        timestamp=datetime.utcnow()
    )
    db_session.add(recent_log)
    await db_session.flush()
    
    # Query with date range (last 5 days)
    date_range = DateRange(
        startDate=datetime.utcnow() - timedelta(days=5),
        endDate=datetime.utcnow() + timedelta(days=1)
    )
    logs = await activity_log_repo.findByUserId(sample_user.userId, date_range)
    
    actions = [log.action for log in logs]
    assert "RECENT_ACTION" in actions
    assert "OLD_ACTION" not in actions


@pytest.mark.asyncio
async def test_find_all(activity_log_repo, db_session, sample_user):
    """Test finding all activity logs."""
    # Create logs
    for i in range(3):
        log = ActivityLog(
            userId=sample_user.userId,
            action=f"ACTION_{i}",
            resourceType="TEST",
            resourceId=str(i)
        )
        db_session.add(log)
    await db_session.flush()
    
    all_logs = await activity_log_repo.findAll()
    
    assert len(all_logs) >= 3


@pytest.mark.asyncio
async def test_find_all_with_date_range(activity_log_repo, db_session, sample_user):
    """Test finding all logs with date range."""
    # Create logs at different times
    old_log = ActivityLog(
        userId=sample_user.userId,
        action="OLD",
        resourceType="TEST",
        resourceId="1",
        timestamp=datetime.utcnow() - timedelta(days=20)
    )
    recent_log = ActivityLog(
        userId=sample_user.userId,
        action="RECENT",
        resourceType="TEST",
        resourceId="2",
        timestamp=datetime.utcnow()
    )
    db_session.add(old_log)
    db_session.add(recent_log)
    await db_session.flush()
    
    # Query last 10 days
    date_range = DateRange(
        startDate=datetime.utcnow() - timedelta(days=10),
        endDate=datetime.utcnow() + timedelta(days=1)
    )
    logs = await activity_log_repo.findAll(date_range)
    
    actions = [log.action for log in logs]
    assert "RECENT" in actions


@pytest.mark.asyncio
async def test_find_recent(activity_log_repo, db_session, sample_user):
    """Test finding recent activity logs with limit."""
    # Create 10 logs
    for i in range(10):
        log = ActivityLog(
            userId=sample_user.userId,
            action=f"ACTION_{i}",
            resourceType="TEST",
            resourceId=str(i)
        )
        db_session.add(log)
    await db_session.flush()
    
    # Get only 5 most recent
    recent_logs = await activity_log_repo.findRecent(limit=5)
    
    assert len(recent_logs) == 5


@pytest.mark.asyncio
async def test_timestamp_ordering(activity_log_repo, sample_user, db_session):
    """Test that logs are ordered by timestamp descending."""
    # Create logs at different times
    log1 = ActivityLog(
        userId=sample_user.userId,
        action="FIRST",
        resourceType="TEST",
        resourceId="1",
        timestamp=datetime.utcnow() - timedelta(hours=2)
    )
    db_session.add(log1)
    await db_session.flush()
    
    log2 = ActivityLog(
        userId=sample_user.userId,
        action="SECOND",
        resourceType="TEST",
        resourceId="2",
        timestamp=datetime.utcnow()
    )
    db_session.add(log2)
    await db_session.flush()
    
    logs = await activity_log_repo.findByUserId(sample_user.userId)
    
    # Most recent should be first
    assert logs[0].action == "SECOND"


@pytest.mark.asyncio
async def test_action_type_persistence(activity_log_repo, sample_user, db_session):
    """Test that different action types are persisted correctly."""
    actions = ["CREATE", "UPDATE", "DELETE", "VIEW", "LOGIN", "LOGOUT"]
    
    for action in actions:
        log = ActivityLog(
            userId=sample_user.userId,
            action=action,
            resourceType="TEST",
            resourceId="1"
        )
        db_session.add(log)
    await db_session.flush()
    
    logs = await activity_log_repo.findByUserId(sample_user.userId)
    saved_actions = {log.action for log in logs}
    
    for action in actions:
        assert action in saved_actions


@pytest.mark.asyncio
async def test_resource_type_persistence(activity_log_repo, sample_user, db_session):
    """Test that different resource types are persisted correctly."""
    resource_types = ["ACCOUNT", "TRANSACTION", "LOAN", "USER"]
    
    for resource_type in resource_types:
        log = ActivityLog(
            userId=sample_user.userId,
            action="CREATE",
            resourceType=resource_type,
            resourceId="1"
        )
        db_session.add(log)
    await db_session.flush()
    
    logs = await activity_log_repo.findByUserId(sample_user.userId)
    saved_types = {log.resourceType for log in logs}
    
    for resource_type in resource_types:
        assert resource_type in saved_types


@pytest.mark.asyncio
async def test_metadata_persistence(activity_log_repo, sample_user, db_session):
    """Test that metadata JSON is persisted correctly."""
    metadata = {
        "ip": "192.168.1.1",
        "browser": "Chrome",
        "os": "Windows",
        "nested": {"key": "value"}
    }
    
    log = ActivityLog(
        userId=sample_user.userId,
        action="LOGIN",
        resourceType="SESSION",
        resourceId="session123",
        metaData=metadata
    )
    
    await activity_log_repo.save(log)
    
    # Verify the log was saved with correct metadata
    result = await activity_log_repo.findByUserId(sample_user.userId)
    saved_log = result[0]
    
    assert saved_log.metaData["ip"] == "192.168.1.1"
    assert saved_log.metaData["browser"] == "Chrome"
    assert saved_log.metaData["nested"]["key"] == "value"
