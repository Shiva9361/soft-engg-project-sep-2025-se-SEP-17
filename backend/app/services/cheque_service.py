from ..schemas.cheque_schema import ChequeValidationRequest, ChequeValidationResponse
import asyncio

class ChequeValidationService:
    """
    Service for validating cheques.
    Currently uses a mock implementation.
    """

    async def validate_cheque(self, request: ChequeValidationRequest) -> ChequeValidationResponse:
        """
        Mocks the cheque validation process.
        In a real scenario, this would involve OCR, fraud detection, etc.
        """
        await asyncio.sleep(1)  # Simulate async operation

        # Mock validation logic
        if "invalid" in request.cheque_image_base64.lower():
            return ChequeValidationResponse(
                is_valid=False,
                message="Mock validation failed: Cheque image marked as 'invalid'.",
                validated_data={"reason": "mock_invalid_keyword"}
            )
        elif request.amount <= 0:
            return ChequeValidationResponse(
                is_valid=False,
                message="Mock validation failed: Amount must be positive.",
                validated_data={"reason": "mock_invalid_amount"}
            )
        elif not request.account_number.isdigit() or len(request.account_number) != 10:
            return ChequeValidationResponse(
                is_valid=False,
                message="Mock validation failed: Account number must be a 10-digit number.",
                validated_data={"reason": "mock_invalid_account_number"}
            )
        else:
            return ChequeValidationResponse(
                is_valid=True,
                message="Mock validation successful.",
                validated_data={
                    "extracted_account": request.account_number,
                    "extracted_amount": request.amount,
                    "cheque_number": "MOCK12345",
                    "date": "2023-10-27"
                }
            )
