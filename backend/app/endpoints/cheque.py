from fastapi import APIRouter, Depends, status, HTTPException, Body
from typing import List
from ..schemas.cheque_schema import ChequeValidationRequest, ChequeValidationResponse, ChequeRequestResponse, ChequeSubmitResponse, ChequeActionRequest
from ..dependencies import get_cheque_validation_service
from ..services.cheque_service import ChequeValidationService
from .users import get_current_user
from ..enums.user_enum import UserRole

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

@router.post("/submit", response_model=ChequeSubmitResponse, status_code=status.HTTP_201_CREATED)
async def submit_cheque_request(
    request: ChequeValidationRequest,
    cheque_service: ChequeValidationService = Depends(get_cheque_validation_service),
    current_user = Depends(get_current_user)
):
    """
    Submits a cheque validation request.
    """
    return await cheque_service.submit_cheque_request(current_user.userId, request)

@router.get("/history", response_model=List[ChequeRequestResponse], status_code=status.HTTP_200_OK)
async def get_my_cheque_history(
    cheque_service: ChequeValidationService = Depends(get_cheque_validation_service),
    current_user = Depends(get_current_user)
):
    """
    Get cheque validation history for the current user.
    """
    return await cheque_service.get_my_cheque_requests(current_user.userId)

@router.get("/requests", response_model=List[ChequeRequestResponse], status_code=status.HTTP_200_OK)
async def get_pending_requests(
    cheque_service: ChequeValidationService = Depends(get_cheque_validation_service),
    current_user = Depends(get_current_user)
):
    """
    Get all pending cheque validation requests (Employee only).
    """
    if current_user.role != UserRole.EMPLOYEE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Employee privileges required."
        )
    return await cheque_service.get_pending_requests()

@router.put("/requests/{request_id}/approve", status_code=status.HTTP_200_OK)
async def approve_cheque_request(
    request_id: int,
    action: ChequeActionRequest = Body(...),
    cheque_service: ChequeValidationService = Depends(get_cheque_validation_service),
    current_user = Depends(get_current_user)
):
    """
    Approve a cheque validation request (Employee only).
    """
    if current_user.role != UserRole.EMPLOYEE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Employee privileges required."
        )
    return await cheque_service.approve_cheque_request(request_id, message=action.message)

@router.put("/requests/{request_id}/reject", status_code=status.HTTP_200_OK)
async def reject_cheque_request(
    request_id: int,
    action: ChequeActionRequest = Body(...),
    cheque_service: ChequeValidationService = Depends(get_cheque_validation_service),
    current_user = Depends(get_current_user)
):
    """
    Reject a cheque validation request (Employee only).
    """
    if current_user.role != UserRole.EMPLOYEE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Employee privileges required."
        )
    if not action.message:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Rejection reason required.")
    return await cheque_service.reject_cheque_request(request_id, message=action.message)

@router.get("/history/all", response_model=List[ChequeRequestResponse], status_code=status.HTTP_200_OK)
async def get_processed_requests(
    cheque_service: ChequeValidationService = Depends(get_cheque_validation_service),
    current_user = Depends(get_current_user)
):
    """
    Get all processed (approved or rejected) cheque requests for employees.
    """
    if current_user.role != UserRole.EMPLOYEE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Employee privileges required."
        )
    return await cheque_service.get_processed_requests()