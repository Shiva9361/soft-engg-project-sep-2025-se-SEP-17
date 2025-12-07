from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.cheque_model import ChequeRequest
from app.enums.cheque_enum import ChequeStatus
from typing import List, Optional

class ChequeRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_request(self, request: ChequeRequest) -> ChequeRequest:
        self.db.add(request)
        await self.db.commit()
        await self.db.refresh(request)
        return request

    async def get_all_requests(self) -> List[ChequeRequest]:
        result = await self.db.execute(select(ChequeRequest))
        return result.scalars().all()
    
    async def get_pending_requests(self) -> List[ChequeRequest]:
        result = await self.db.execute(select(ChequeRequest).filter(ChequeRequest.status == ChequeStatus.PENDING))
        return result.scalars().all()

    async def get_request_by_id(self, request_id: int) -> Optional[ChequeRequest]:
        result = await self.db.execute(select(ChequeRequest).filter(ChequeRequest.id == request_id))
        return result.scalar_one_or_none()

    async def update_status(self, request_id: int, status: ChequeStatus, message: Optional[str] = None) -> Optional[ChequeRequest]:
        request = await self.get_request_by_id(request_id)
        if request:
            request.status = status
            if message:
                request.employee_message = message
            await self.db.commit()
            await self.db.refresh(request)
        return request

    async def get_processed_requests_by_status(self, statuses: List[ChequeStatus]) -> List[ChequeRequest]:
        result = await self.db.execute(select(ChequeRequest).filter(ChequeRequest.status.in_(statuses)))
        return result.scalars().all()

    async def get_requests_by_user_id(self, user_id: int) -> List[ChequeRequest]:
        result = await self.db.execute(select(ChequeRequest).filter(ChequeRequest.user_id == user_id).order_by(ChequeRequest.created_at.desc()))
        return result.scalars().all()
