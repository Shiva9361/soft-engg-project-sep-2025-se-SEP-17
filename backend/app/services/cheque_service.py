from ..schemas.cheque_schema import ChequeValidationRequest, ChequeValidationResponse, ChequeSubmitResponse, ChequeRequestResponse
from typing import Optional, List
from ..enums.cheque_enum import ChequeStatus
from ..repository.cheque_repository import ChequeRepository
from fastapi import HTTPException, status
import pytesseract
from PIL import Image
import re
import io
import base64
import json
from groq import Groq
from ..config import settings

class ChequeValidationService:
    """
    Service for validating cheques using OCR and Groq Vision AI.
    """

    def __init__(self, repo: ChequeRepository):
        self.repo = repo

    async def validate_cheque(self, request: ChequeValidationRequest) -> ChequeValidationResponse:
        """
        Validates a cheque by performing OCR on the image to extract and validate the date and amount.
        If OCR fails, it falls back to Groq Vision AI.
        """
        try:
            # Decode the base64 image
            image_data = base64.b64decode(request.cheque_image_base64)
            image = Image.open(io.BytesIO(image_data))

            # Use pytesseract to do OCR on the image
            # OCR logic commented out as per request to rely on Groq Vision AI
            # """
            # extracted_text = pytesseract.image_to_string(image)

            # # Use regex to find date, amount, and account number
            # date_pattern = r'\d{2}/\d{2}/\d{4}'
            # amount_pattern = r'\d+\.\d{2}'
            # account_pattern = r'\b\d{9,18}\b'

            # date_match = re.search(date_pattern, extracted_text)
            # amount_match = re.search(amount_pattern, extracted_text)
            # account_match = re.search(account_pattern, extracted_text)

            # date = date_match.group(0) if date_match else None
            # amount = float(amount_match.group(0)) if amount_match else None
            # account_number = account_match.group(0) if account_match else None

            # if date and amount and account_number:
            #     return ChequeValidationResponse(
            #         is_valid=True,
            #         message="Cheque validation successful (OCR).",
            #         validated_data={
            #             "extracted_date": date,
            #             "extracted_amount": amount,
            #             "extracted_account_number": account_number,
            #         }
            #     )
            # """
            
            # Fallback to Groq Vision AI if OCR fails (or is disabled)
            print("OCR skipped/failed. Attempting fallback to Groq Vision AI...")
            
            # Convert image to JPEG to ensure compatibility (solves potential WebP issues)
            img_byte_arr = io.BytesIO()
            image = image.convert("RGB") # Ensure valid mode for JPEG
            image.save(img_byte_arr, format='JPEG')
            img_byte_arr = img_byte_arr.getvalue()
            jpeg_base64 = base64.b64encode(img_byte_arr).decode('utf-8')

            client = Groq(api_key=settings.GROQ_API_KEY)
            
            completion = client.chat.completions.create(
                model="meta-llama/llama-4-maverick-17b-128e-instruct",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text", 
                                "text": (
                                    "Analyze the provided image. First, determine if it is a valid bank cheque. "
                                    "Return a valid JSON object with the following keys:\n"
                                    "- 'is_cheque': boolean (true if it is a cheque, false otherwise)\n"
                                    "- 'extracted_date': string (date found on the cheque in DD/MM/YYYY format, or null if not found or illegible)\n"
                                    "- 'extracted_amount': number (numeric amount found, or null if not found or illegible)\n"
                                    "- 'extracted_account_number': string (account number found on the cheque, or null if not found or illegible)\n\n"
                                    "Rules:\n"
                                    "1. Be strict. If the image is not a cheque, set 'is_cheque' to false and other fields to null.\n"
                                    "2. Do NOT guess or hallucinate information. Only extract what is clearly visible.\n"
                                    "3. Return ONLY the JSON object. No markdown, no explanations."
                                )
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{jpeg_base64}"
                                }
                            }
                        ]
                    }
                ],
                temperature=0,
                max_tokens=1024,
                top_p=1,
                stream=False,
                stop=None,
            )
            
            content = completion.choices[0].message.content
            # Clean up response if it contains markdown code blocks
            content = content.replace("```json", "").replace("```", "").strip()
            
            try:
                data = json.loads(content)
                is_cheque = data.get("is_cheque", False)
                groq_date = data.get("extracted_date")
                groq_amount = data.get("extracted_amount")
                groq_account_number = data.get("extracted_account_number")
                
                if not is_cheque:
                     return ChequeValidationResponse(
                        is_valid=False,
                        message="Groq AI analysis determined this is not a valid cheque.",
                        validated_data={}
                    )

                if groq_date and groq_amount is not None and groq_account_number:
                     # Verify if the extracted amount matches the requested amount
                     extracted_amount_float = float(groq_amount)
                     if extracted_amount_float != request.amount:
                         return ChequeValidationResponse(
                             is_valid=False,
                             message=f"Cheque validation failed: Amount mismatch. Request: {request.amount}, Extracted: {extracted_amount_float}",
                             validated_data={
                                 "extracted_date": groq_date,
                                 "extracted_amount": extracted_amount_float,
                                 "extracted_account_number": groq_account_number,
                             }
                         )

                     # Verify if the extracted account number matches the requested account number
                     if str(groq_account_number).strip() != str(request.account_number).strip():
                         return ChequeValidationResponse(
                             is_valid=False,
                             message=f"Cheque validation failed: Account number mismatch. Request: {request.account_number}, Extracted: {groq_account_number}",
                             validated_data={
                                 "extracted_date": groq_date,
                                 "extracted_amount": extracted_amount_float,
                                 "extracted_account_number": groq_account_number,
                             }
                         )
                     
                     return ChequeValidationResponse(
                        is_valid=True,
                        message="Cheque validation successful (Groq AI).",
                        validated_data={
                            "extracted_date": groq_date,
                            "extracted_amount": extracted_amount_float,
                            "extracted_account_number": groq_account_number,
                        }
                    )
                else:
                    return ChequeValidationResponse(
                        is_valid=False,
                        message="Groq AI identified a cheque but could not clearly read the date, amount, or account number.",
                        validated_data={
                            "extracted_date": groq_date,
                            "extracted_amount": groq_amount,
                            "extracted_account_number": groq_account_number
                        }
                    )

            except json.JSONDecodeError:
                print(f"Failed to parse Groq response: {content}")

            return ChequeValidationResponse(
                is_valid=False,
                message="Failed to extract date and amount from the cheque (OCR and AI).",
                validated_data={}
            )

        except Exception as e:
            print(f"Error in validate_cheque: {e}")
            return ChequeValidationResponse(
                is_valid=False,
                message=f"An error occurred during cheque validation: {e}",
                validated_data={}
            )

    async def submit_cheque_request(self, user_id: int, request: ChequeValidationRequest) -> ChequeSubmitResponse:
        """
        Submits a cheque validation request to the database.
        """
        # First, validate the cheque again (or rely on frontend passing valid data, but safer to re-validate)
        # For now, we assume the user sends the same data they validated.
        # We will store the validation result.
        
        validation_result = await self.validate_cheque(request)
        
        # Create the ChequeRequest record
        # Prepare data to store
        data_to_store = validation_result.validated_data.copy() if validation_result.validated_data else {}
        data_to_store['validation_message'] = validation_result.message

        # Import locally to avoid circular import if needed, or rely on model import
        from ..models.cheque_model import ChequeRequest

        new_request = ChequeRequest(
            user_id=user_id,
            amount=request.amount,
            account_number=request.account_number,
            cheque_image_base64=request.cheque_image_base64,
            status=ChequeStatus.PENDING,
            automated_validation_result=data_to_store if validation_result.is_valid else None
        )
        
        created_request = await self.repo.create_request(new_request)
        
        return ChequeSubmitResponse(
            message="Cheque submitted successfully for approval.",
            request_id=created_request.id,
            status=created_request.status
        )

    async def get_pending_requests(self) -> list[ChequeRequestResponse]:
        """
        Retrieves all pending cheque requests.
        """
        requests = await self.repo.get_pending_requests()
        return requests

    async def get_processed_requests(self) -> list[ChequeRequestResponse]:
        """
        Retrieves all processed (approved or rejected) cheque requests for employees.
        """
        requests = await self.repo.get_processed_requests_by_status([ChequeStatus.APPROVED, ChequeStatus.REJECTED])
        return requests

    async def approve_cheque_request(self, request_id: int, message: Optional[str] = None) -> dict:
        """
        Approves a cheque request and optionally stores an employee note.
        """
        cheque_request = await self.repo.update_status(request_id, ChequeStatus.APPROVED, message)

        if not cheque_request:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cheque request not found")

        return {"message": "Cheque request approved successfully"}

    async def reject_cheque_request(self, request_id: int, message: str) -> dict:
        """
        Rejects a cheque request and stores a required employee note.
        """
        cheque_request = await self.repo.update_status(request_id, ChequeStatus.REJECTED, message)

        if not cheque_request:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cheque request not found")

        return {"message": "Cheque request rejected successfully"}

    async def get_my_cheque_requests(self, user_id: int) -> list[ChequeRequestResponse]:
        """
        Retrieves all cheque requests for a specific user.
        """
        requests = await self.repo.get_requests_by_user_id(user_id)
        return requests