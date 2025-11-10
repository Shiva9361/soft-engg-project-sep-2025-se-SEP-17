from typing import List, Optional
from datetime import datetime, timedelta
from ..models.admin_model import DashboardMetrics
from ..schemas.admin_schema import DateRange

class MetricsRepository:
    """Implements the MetricsRepository interface for dashboard metrics operations with dummy data."""

    def __init__(self):
        # Dummy data storage
        self._dummy_metrics: List[DashboardMetrics] = self._generate_dummy_metrics()

    def _generate_dummy_metrics(self) -> List[DashboardMetrics]:
        """Generate dummy dashboard metrics."""
        base_time = datetime.now()
        return [
            DashboardMetrics(
                metricsId="metrics_001",
                timestamp=base_time.replace(hour=0, minute=0) - timedelta(days=2),
                activeUsers=1250,
                totalTransactions=5432,
                fraudAlertsCount=3,
                loanApplicationsCount=45,
                systemHealth="HEALTHY"
            ),
            DashboardMetrics(
                metricsId="metrics_002",
                timestamp=base_time.replace(hour=0, minute=0) - timedelta(days=1),
                activeUsers=1380,
                totalTransactions=6120,
                fraudAlertsCount=5,
                loanApplicationsCount=52,
                systemHealth="HEALTHY"
            ),
            DashboardMetrics(
                metricsId="metrics_003",
                timestamp=base_time.replace(hour=0, minute=0),
                activeUsers=1520,
                totalTransactions=6780,
                fraudAlertsCount=2,
                loanApplicationsCount=48,
                systemHealth="HEALTHY"
            ),
            DashboardMetrics(
                metricsId="metrics_004",
                timestamp=base_time.replace(hour=12, minute=0),
                activeUsers=1680,
                totalTransactions=7450,
                fraudAlertsCount=4,
                loanApplicationsCount=55,
                systemHealth="HEALTHY"
            ),
        ]

    async def save(self, metrics: DashboardMetrics) -> DashboardMetrics:
        """Saves a DashboardMetrics object and returns the saved object."""
        self._dummy_metrics.append(metrics)
        return metrics

    async def findByDateRange(self, dateRange: DateRange) -> List[DashboardMetrics]:
        """Retrieves a List<DashboardMetrics> for a given date range."""
        return [
            metrics for metrics in self._dummy_metrics
            if dateRange.startDate <= metrics.timestamp <= dateRange.endDate
        ]

    async def findLatest(self) -> Optional[DashboardMetrics]:
        """Retrieves the most recent metrics."""
        if not self._dummy_metrics:
            return None
        return max(self._dummy_metrics, key=lambda m: m.timestamp)

