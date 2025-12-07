from pydantic import BaseModel, Field
from typing import Optional

class ChequeValidationRequest(BaseModel):
    cheque_image_base64: str = Field(..., description="Base64 encoded image of the cheque.")
    account_number: str = Field(..., description="Account number to validate the cheque against.")
    amount: float = Field(..., description="Amount specified on the cheque.")

class ChequeValidationResponse(BaseModel):
    is_valid: bool = Field(..., description="True if the cheque is valid, False otherwise.")
    message: str = Field(..., description="A message indicating the validation result.")
    validated_data: Optional[dict] = Field(None, description="Extracted and validated data from the cheque.")

class ChequeSubmitResponse(BaseModel):
    message: str = Field(..., description="Submission status message.")
    request_id: int = Field(..., description="ID of the submitted cheque request.")
    status: str = Field(..., description="Current status of the request.")

from datetime import datetime
from app.enums.cheque_enum import ChequeStatus

class ChequeRequestResponse(BaseModel):
    id: int
    user_id: int
    amount: float
    account_number: str
    cheque_image_base64: str
    status: ChequeStatus
    automated_validation_result: Optional[dict]
    employee_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class ChequeActionRequest(BaseModel):
    message: Optional[str] = None  # Employee note for approval/rejection