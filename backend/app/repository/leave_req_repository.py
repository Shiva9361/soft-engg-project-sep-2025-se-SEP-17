# File: app/repository/leave_repository.py

from sqlalchemy.ext.asyncio import AsyncSession
from ..models.leavereq_model import LeaveRequest
from ..schemas.leavereq_schema import LeaveRequestCreate

class LeaveRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, employee_id: int, leave_data: LeaveRequestCreate) -> LeaveRequest:
        """Creates a new leave request in the database."""
        new_request = LeaveRequest(
            employee_id=employee_id,
            start_date=leave_data.start_date,
            end_date=leave_data.end_date,
            reason=leave_data.reason
        )
        self.db.add(new_request)
        await self.db.commit()
        await self.db.refresh(new_request)
        return new_request