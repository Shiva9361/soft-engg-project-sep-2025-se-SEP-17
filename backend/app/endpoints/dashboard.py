from fastapi import APIRouter, Depends, status, HTTPException
from ..schemas.dashboard_schema import DashboardResponse, EmployeeTasksResponse
from ..models.user_model import User
from ..dependencies import get_dashboard_service, get_leave_repo
from ..services.dashboard_service import DashboardService
from ..schemas.leavereq_schema import LeaveRequestCreate, LeaveRequestResponse
from ..repository.leave_req_repository import LeaveRepository
from .users import get_current_user # Re-use authentication
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db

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


@router.get("/employee/tasks", response_model=EmployeeTasksResponse)
async def get_employee_tasks(
    dashboard_service: DashboardService = Depends(get_dashboard_service),
    db: AsyncSession = Depends(get_db),
):
    """
    Fetches the prioritized list of tasks for the employee's dashboard dynamically 
    by retrieving data from the LoanApplication and ChequeRequest models.
    """
    
    return await dashboard_service.get_employee_tasks_data(db=db)



@router.post("/leave/", response_model=LeaveRequestResponse, status_code=status.HTTP_201_CREATED)
async def submit_leave_request(
    leave_data: LeaveRequestCreate,
    leave_repo: LeaveRepository = Depends(get_leave_repo),
    # Get the ID of the employee making the request
    employee: User = Depends(get_current_user)
):
    """
    Allows an authenticated employee to submit a leave request for a specific date range.
    """
    
    # Check business logic (e.g., maximum concurrent days) before submission
    if leave_data.start_date > leave_data.end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Start date cannot be after the end date."
        )
    employee_id = employee.userId
    new_leave_request = await leave_repo.create(employee_id, leave_data)
    
    return new_leave_request