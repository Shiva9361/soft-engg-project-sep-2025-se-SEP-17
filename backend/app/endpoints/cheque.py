from fastapi import APIRouter, Depends, status
from ..schemas.cheque_schema import ChequeValidationRequest, ChequeValidationResponse
from ..dependencies import get_cheque_validation_service
from ..services.cheque_service import ChequeValidationService
from .users import get_current_user # Assuming get_current_user is in users.py

router = APIRouter(
    prefix="/cheque",
    tags=["Cheque Validation"],
    dependencies=[Depends(get_current_user)] # Requires authentication
)

@router.post("/validate", response_model=ChequeValidationResponse, status_code=status.HTTP_200_OK)
async def validate_cheque_endpoint(
    request: ChequeValidationRequest,
    cheque_service: ChequeValidationService = Depends(get_cheque_validation_service)
):
    """
    Validates a cheque image using the ChequeValidationService.
    """
    return await cheque_service.validate_cheque(request)
