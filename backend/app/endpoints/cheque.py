from fastapi import APIRouter, Depends, status
from typing import List
from ..schemas.cheque_schema import ChequeValidationRequest, ChequeValidationResponse, ChequeRequestResponse
from ..dependencies import get_cheque_validation_service
from ..services.cheque_service import ChequeValidationService
from .users import get_current_user

router = APIRouter(
    prefix="/cheque",
    tags=["Cheque Validation"],
    dependencies=[Depends(get_current_user)]  # Requires authentication
)


@router.post("/validate", response_model=ChequeValidationResponse, status_code=status.HTTP_200_OK)
async def validate_cheque_endpoint(
    request: ChequeValidationRequest,
    cheque_service: ChequeValidationService = Depends(
        get_cheque_validation_service)
):
    """
    Validates a cheque image using the ChequeValidationService.
    """
    return await cheque_service.validate_cheque(request)

@router.post("/submit", status_code=status.HTTP_201_CREATED)
async def submit_cheque_request(
    request: ChequeValidationRequest,
    cheque_service: ChequeValidationService = Depends(get_cheque_validation_service),
    current_user = Depends(get_current_user)
):
    """
    Submits a cheque validation request.
    """
    return await cheque_service.submit_cheque_request(current_user.userId, request)

@router.get("/requests", response_model=List[ChequeRequestResponse], status_code=status.HTTP_200_OK)
async def get_pending_requests(
    cheque_service: ChequeValidationService = Depends(get_cheque_validation_service),
    current_user = Depends(get_current_user)
):
    """
    Get all pending cheque validation requests (Employee only).
    """
    # TODO: Add role check for employee
    return await cheque_service.get_pending_requests()

@router.put("/requests/{request_id}/approve", status_code=status.HTTP_200_OK)
async def approve_cheque_request(
    request_id: int,
    cheque_service: ChequeValidationService = Depends(get_cheque_validation_service),
    current_user = Depends(get_current_user)
):
    """
    Approve a cheque validation request (Employee only).
    """
    # TODO: Add role check for employee
    return await cheque_service.approve_cheque_request(request_id)

@router.put("/requests/{request_id}/reject", status_code=status.HTTP_200_OK)
async def reject_cheque_request(
    request_id: int,
    cheque_service: ChequeValidationService = Depends(get_cheque_validation_service),
    current_user = Depends(get_current_user)
):
    """
    Reject a cheque validation request (Employee only).
    """
    # TODO: Add role check for employee
    return await cheque_service.reject_cheque_request(request_id)
