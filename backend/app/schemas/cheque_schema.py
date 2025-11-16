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
