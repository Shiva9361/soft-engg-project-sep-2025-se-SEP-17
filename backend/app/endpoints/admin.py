# app/routers/admin.py (FIXED ENDPOINT)
from fastapi import APIRouter, Depends, Query, HTTPException, status
from typing import Optional, List
from datetime import datetime, timedelta, date
from sqlalchemy.ext.asyncio import AsyncSession
# Import fixed schemas
from ..schemas.admin_schema import (
    DashboardMetricsResponse, # Use the Pydantic model directly
    ActivityLogResponse,
    ReportRequest,
    ReportResponse,
    DateRange
)
from ..services.admin_service import AdminService
from ..dependencies import get_admin_service, get_user_service, get_db
from ..models.admin_model import ActivityLog
from .users import get_current_admin # Ensure this dependency is available
from ..models.leavereq_model import LeaveRequest

from ..enums.user_enum import UserRole
from ..schemas.user_schema import UserCreate, UserResponse, UserUpdate
from ..services.user_service import UserService
from sqlalchemy.future import select

router = APIRouter(
    prefix="/admin", 
    tags=["Admin & Analytics"], 
    dependencies=[Depends(get_current_admin)] # Apply ADMIN protection
)

@router.get("/dashboard/metrics", response_model=DashboardMetricsResponse)
async def get_dashboard_metrics(
    startDate: Optional[datetime] = Query(None, description="Start date for metrics range"),
    endDate: Optional[datetime] = Query(None, description="End date for metrics range"),
    admin_service: AdminService = Depends(get_admin_service)
):
    """(C: AdminService.getDashboardMetrics) Get dashboard metrics for the current period."""
    # Since we calculate metrics dynamically, date range is mostly ignored, 
    # but we pass it if needed for future implementation
    date_range = None
    if startDate and endDate:
        date_range = DateRange(startDate=startDate, endDate=endDate)
    
    return await admin_service.getDashboardMetrics(date_range)

@router.get("/users/{user_id}/activity", response_model=List[ActivityLogResponse])
async def get_user_activity(
    user_id: str,
    startDate: Optional[datetime] = Query(None, description="Start date for activity range"),
    endDate: Optional[datetime] = Query(None, description="End date for activity range"),
    admin_service: AdminService = Depends(get_admin_service)
):
    """(C: AdminService.getUserActivity) Get activity logs for a specific user."""
    date_range = None
    if startDate and endDate:
        date_range = DateRange(startDate=startDate, endDate=endDate)
    
    logs = await admin_service.getUserActivity(user_id, date_range)
    # Convert list of SQLAlchemy models to list of Pydantic models for response
    return [ActivityLogResponse.model_validate(log) for log in logs] 


@router.post("/reports/generate", response_model=ReportResponse)
async def generate_report(
    report_request: ReportRequest,
    admin_service: AdminService = Depends(get_admin_service)
):
    """(C: AdminService.generateReport) Generate a report (e.g., Monthly/Quarterly)."""
    # Assuming reportType in ReportRequest is either "Monthly", "Quarterly", or "system_metrics"
    return await admin_service.generateReport(
        report_request.reportType,
        report_request.parameters
    )

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def add_new_employee(
    user_data: UserCreate, 
    user_service: UserService = Depends(get_user_service)
):
    """
    Adds a new employee/staff member. 
    The 'Bank Employee' field maps to the UserRole.
    """
    # Ensure the provided role is a staff role or customer
    if user_data.role not in [UserRole.EMPLOYEE, UserRole.BRANCH_OFFICER, UserRole.CUSTOMER]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid role '{user_data.role}' provided for employee creation."
        )
        
    return await user_service.createUser(user_data)

# --- 2. GET: Employee List (Matches 'Employee List' section) ---
@router.get("/list", response_model=List[UserResponse])
async def get_employee_list(
    skip: int = 0, limit: int = 100,
    user_service: UserService = Depends(get_user_service),
    db: AsyncSession = Depends(get_db)
):
    """Retrieves a list of all staff members (Admin, Employee, Branch Officer) for management view."""
    employees = await user_service.get_employees(skip=skip, limit=limit)
    # return employees

    if not employees:
        return []

    # 2. Get today's date (timezone-aware comparison is best, but using naive date for simplicity here)
    today_date = date.today()

    # 3. Query the database for today's approved or pending leave requests
    # Query: Select all leave requests where today's date falls between start_date and end_date (inclusive)
    leave_query = select(LeaveRequest.employee_id).filter(
        LeaveRequest.start_date <= today_date,
        LeaveRequest.end_date >= today_date,
    )
    
    # Execute the query and get a set of employee IDs on leave today
    result = await db.execute(leave_query)
    employees_on_leave_ids = {row[0] for row in result.all()}
    
    # 4. Modify the status in the Pydantic response data
    updated_employees_list = []
    
    for employee in employees:
        # Check if the employee's ID is in the set of IDs on leave
        if employee.userId in employees_on_leave_ids:
            # Modify the status field (assuming UserResponse has a 'status' or similar field)
            # NOTE: You may need to adapt 'status' based on the actual field name in UserResponse.
            employee.status = "Inactive"
        else:
            employee.status = "Active" 

            
        updated_employees_list.append(employee)
        
    return updated_employees_list


# --- 3. PATCH: Update Employee Status/Details ('Active' / 'On Leave') ---
@router.patch("/{user_id}", response_model=UserResponse)
async def update_employee_details(
    user_id: int,
    user_data: UserUpdate,
    user_service: UserService = Depends(get_user_service)
):
    """
    Updates non-sensitive employee details or status (e.g., changing 'is_active' 
    to manage 'On Leave' status).
    """
    # The 'Active' / 'On Leave' status should be handled by the 'is_active' field in UserUpdate.
    # Frontend sends {"is_active": false} for "On Leave".
    
    # Optional: Prevent role change to Customer here if this is strictly for employees
    if user_data.role == UserRole.CUSTOMER:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot demote staff to Customer role via this endpoint.")
        
    return await user_service.updateUser(user_id, user_data)