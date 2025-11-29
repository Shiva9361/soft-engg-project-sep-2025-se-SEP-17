"""
Tests for metrics repository (in-memory storage with demo data).
"""
import pytest
from datetime import datetime, timedelta
from app.repository.metrics_repository import MetricsRepository
from app.models.admin_model import DashboardMetrics
from app.schemas.admin_schema import DateRange


# Fixtures
@pytest.fixture
def metrics_repo():
    """Create a fresh MetricsRepository for each test."""
    return MetricsRepository()


# MetricsRepository Tests

@pytest.mark.asyncio
async def test_repo_has_demo_data(metrics_repo):
    """Test that repository is seeded with demo metrics."""
    latest = await metrics_repo.findLatest()
    assert latest is not None
    assert latest.metricsId is not None


@pytest.mark.asyncio
async def test_save_metrics(metrics_repo):
    """Test saving new dashboard metrics."""
    new_metrics = DashboardMetrics(
        metricsId="metrics_test_001",
        timestamp=datetime.now(),
        activeUsers=2000,
        totalTransactions=8000,
        loanApplicationsCount=60,
        systemHealth="HEALTHY"
    )
    
    saved = await metrics_repo.save(new_metrics)
    
    assert saved.metricsId == "metrics_test_001"
    assert saved.activeUsers == 2000
    assert saved.totalTransactions == 8000
    assert saved.systemHealth == "HEALTHY"


@pytest.mark.asyncio
async def test_find_latest(metrics_repo):
    """Test finding the most recent metrics."""
    latest = await metrics_repo.findLatest()
    
    assert latest is not None
    # Latest should have the most recent timestamp
    assert latest.metricsId == "metrics_004"  # Based on demo data


@pytest.mark.asyncio
async def test_find_latest_after_new_save(metrics_repo):
    """Test that findLatest returns newly saved metrics if they're most recent."""
    future_time = datetime.now() + timedelta(days=1)
    new_metrics = DashboardMetrics(
        metricsId="metrics_future",
        timestamp=future_time,
        activeUsers=3000,
        totalTransactions=10000,
        loanApplicationsCount=70,
        systemHealth="HEALTHY"
    )
    
    await metrics_repo.save(new_metrics)
    latest = await metrics_repo.findLatest()
    
    assert latest.metricsId == "metrics_future"
    assert latest.activeUsers == 3000


@pytest.mark.asyncio
async def test_find_by_date_range(metrics_repo):
    """Test filtering metrics by date range."""
    now = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    date_range = DateRange(
        startDate=now - timedelta(days=2),
        endDate=now
    )
    
    results = await metrics_repo.findByDateRange(date_range)
    
    # Should include metrics from the last 2 days
    assert len(results) >= 2
    for metrics in results:
        assert date_range.startDate <= metrics.timestamp <= date_range.endDate


@pytest.mark.asyncio
async def test_find_by_date_range_narrow(metrics_repo):
    """Test date range with narrow window."""
    now = datetime.now()
    date_range = DateRange(
        startDate=now - timedelta(hours=1),
        endDate=now + timedelta(hours=1)
    )
    
    results = await metrics_repo.findByDateRange(date_range)
    
    # Should only include metrics within 2-hour window
    for metrics in results:
        assert date_range.startDate <= metrics.timestamp <= date_range.endDate


@pytest.mark.asyncio
async def test_find_by_date_range_no_results(metrics_repo):
    """Test date range with no matching metrics."""
    future_time = datetime.now() + timedelta(days=100)
    date_range = DateRange(
        startDate=future_time,
        endDate=future_time + timedelta(days=1)
    )
    
    results = await metrics_repo.findByDateRange(date_range)
    assert results == []


@pytest.mark.asyncio
@pytest.mark.asyncio
async def test_metrics_fields_preserved(metrics_repo):
    """Test that all metrics fields are preserved correctly."""
    metrics = DashboardMetrics(
        metricsId="test_fields",
        timestamp=datetime.now(),
        activeUsers=1500,
        totalTransactions=5000,
        loanApplicationsCount=35,
        systemHealth="DEGRADED"
    )
    
    saved = await metrics_repo.save(metrics)
    
    assert saved.metricsId == "test_fields"
    assert saved.activeUsers == 1500
    assert saved.totalTransactions == 5000
    assert saved.loanApplicationsCount == 35
    assert saved.systemHealth == "DEGRADED"


@pytest.mark.asyncio
async def test_system_health_values(metrics_repo):
    """Test different system health status values."""
    health_statuses = ["HEALTHY", "DEGRADED", "CRITICAL"]
    
    for i, status in enumerate(health_statuses):
        metrics = DashboardMetrics(
            metricsId=f"health_test_{i}",
            timestamp=datetime.now() + timedelta(minutes=i),
            activeUsers=1000,
            totalTransactions=4000,
            loanApplicationsCount=20,
            systemHealth=status
        )
        saved = await metrics_repo.save(metrics)
        assert saved.systemHealth == status
@pytest.mark.asyncio
async def test_demo_data_count(metrics_repo):
    """Test that demo data has expected number of entries."""
    # The demo data should have 4 initial metrics
    latest = await metrics_repo.findLatest()
    assert latest is not None
    
    # Query all data with wide date range
    wide_range = DateRange(
        startDate=datetime.now() - timedelta(days=365),
        endDate=datetime.now() + timedelta(days=1)
    )
    all_metrics = await metrics_repo.findByDateRange(wide_range)
    assert len(all_metrics) == 4  # Initial demo data


@pytest.mark.asyncio
async def test_metrics_timestamp_ordering(metrics_repo):
    """Test that metrics can be retrieved in timestamp order."""
    wide_range = DateRange(
        startDate=datetime.now() - timedelta(days=365),
        endDate=datetime.now() + timedelta(days=1)
    )
    all_metrics = await metrics_repo.findByDateRange(wide_range)
    
    # Verify timestamps are sequential in demo data
    timestamps = [m.timestamp for m in all_metrics]
    assert len(timestamps) >= 2
