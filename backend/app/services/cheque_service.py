from ..schemas.cheque_schema import ChequeValidationRequest, ChequeValidationResponse
import pytesseract
from PIL import Image
import re
import io
import base64

class ChequeValidationService:
    """
    Service for validating cheques using OCR.
    """

    async def validate_cheque(self, request: ChequeValidationRequest) -> ChequeValidationResponse:
        """
        Validates a cheque by performing OCR on the image to extract and validate the date and amount.
        """
        try:
            # Decode the base64 image
            image_data = base64.b64decode(request.cheque_image_base64)
            image = Image.open(io.BytesIO(image_data))

            # Use pytesseract to do OCR on the image
            extracted_text = pytesseract.image_to_string(image)

            # Use regex to find date and amount
            date_pattern = r'\d{2}/\d{2}/\d{4}'
            amount_pattern = r'\d+\.\d{2}'

            date_match = re.search(date_pattern, extracted_text)
            amount_match = re.search(amount_pattern, extracted_text)

            date = date_match.group(0) if date_match else None
            amount = float(amount_match.group(0)) if amount_match else None

            if date and amount:
                return ChequeValidationResponse(
                    is_valid=True,
                    message="Cheque validation successful.",
                    validated_data={
                        "extracted_date": date,
                        "extracted_amount": amount,
                    }
                )
            else:
                return ChequeValidationResponse(
                    is_valid=False,
                    message="Failed to extract date and amount from the cheque.",
                    validated_data={}
                )

        except Exception as e:
            return ChequeValidationResponse(
                is_valid=False,
                message=f"An error occurred during cheque validation: {e}",
                validated_data={}
            )
