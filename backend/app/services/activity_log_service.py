from typing import Dict, Any, Optional
from fastapi import Request, Depends
from ..repository.activity_log_repository import ActivityLogRepository
from ..models.admin_model import ActivityLog # Assuming a basic schema for creation

class ActivityLogService:
    """Handles the creation and saving of system activity log entries."""
    
    def __init__(self, activity_log_repo: ActivityLogRepository):
        self.activity_log_repo = activity_log_repo

    async def log_activity(
        self,
        user_id: int,
        action: str,
        resource_type: str,
        resource_id: Optional[str] = None,
        meta_data: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
    ) -> None:
        """Constructs and saves an ActivityLog entry."""
        
        # NOTE: We can often get the IP from the request object in a middleware, 
        # but for simplicity here, we rely on the caller to provide it or leave it blank.
        
        log_entry = ActivityLog(
            userId=user_id,
            action=action,
            resourceType=resource_type,
            resourceId=resource_id,
            ipAddress=ip_address,
            metaData=meta_data or {},
        )
        
        # The repository uses flush(), not commit(), for performance.
        await self.activity_log_repo.save(log_entry)