from fastapi import APIRouter, Depends
from ..schemas.dashboard_schema import DashboardResponse
from ..models.user_model import User
from ..dependencies import get_dashboard_service
from ..services.dashboard_service import DashboardService
from .users import get_current_user # Re-use authentication

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
    dependencies=[Depends(get_current_user)]
)

@router.get("/customer/overview", response_model=DashboardResponse)
async def get_customer_dashboard_overview(
    dashboard_service: DashboardService = Depends(get_dashboard_service),
    current_user: User = Depends(get_current_user)
):
    """
    Fetches all aggregated data required for the Customer Dashboard in one optimized API call.
    (Current Balance, Loan Count, Transactions, etc.)
    """
    return await dashboard_service.get_customer_dashboard_data(current_user.userId)