# app/repository/activity_log_repository.py (NEW/FIXED FILE)
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc
from datetime import datetime
from ..models.admin_model import ActivityLog
from ..schemas.admin_schema import DateRange

class ActivityLogRepository:
    """I: ActivityLogRepository - Database access for ActivityLog."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # save(log: ActivityLog)
    async def save(self, log: ActivityLog) -> None:
        """Saves a single activity log entry. Used for logging every API call."""
        self.db.add(log)
        await self.db.commit()

    # findByUserId(userId, dateRange): List<ActivityLog>
    async def findByUserId(self, user_id: int, dateRange: Optional[DateRange] = None) -> List[ActivityLog]:
        """Fetches activity logs for a specific user within a date range."""
        query = select(ActivityLog).filter(ActivityLog.userId == user_id)
        
        if dateRange:
            query = query.filter(ActivityLog.timestamp.between(dateRange.startDate, dateRange.endDate))
            
        result = await self.db.execute(
            query.order_by(desc(ActivityLog.timestamp))
        )
        return result.scalars().all()

    # findAll(dateRange): List<ActivityLog> (Helper for Admin Reports)
    async def findAll(self, dateRange: Optional[DateRange] = None) -> List[ActivityLog]:
        """Fetches all activity logs within a date range."""
        query = select(ActivityLog)
        
        if dateRange:
            query = query.filter(ActivityLog.timestamp.between(dateRange.startDate, dateRange.endDate))
            
        result = await self.db.execute(
            query.order_by(desc(ActivityLog.timestamp))
        )
        return result.scalars().all()
    
    # findRecent(limit) (Helper for Admin Dashboard Recent Activities)
    async def findRecent(self, limit: int = 5) -> List[ActivityLog]:
        """Fetches the most recent activities across all users."""
        result = await self.db.execute(
            select(ActivityLog)
            .order_by(desc(ActivityLog.timestamp))
            .limit(limit)
        )
        return result.scalars().all()