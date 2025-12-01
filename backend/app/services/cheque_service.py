from ..schemas.cheque_schema import ChequeValidationRequest, ChequeValidationResponse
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
                    message="Cheque validation successful (OCR).",
                    validated_data={
                        "extracted_date": date,
                        "extracted_amount": amount,
                    }
                )
            
            # Fallback to Groq Vision AI if OCR fails
            print("OCR failed to extract data. Attempting fallback to Groq Vision AI...")
            
            # Convert image to JPEG to ensure compatibility (solves potential WebP issues)
            img_byte_arr = io.BytesIO()
            image = image.convert("RGB") # Ensure valid mode for JPEG
            image.save(img_byte_arr, format='JPEG')
            img_byte_arr = img_byte_arr.getvalue()
            jpeg_base64 = base64.b64encode(img_byte_arr).decode('utf-8')

            client = Groq(api_key=settings.GROQ_API_KEY)
            
            completion = client.chat.completions.create(
                model="meta-llama/llama-4-scout-17b-16e-instruct",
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
                                    "- 'extracted_amount': number (numeric amount found, or null if not found or illegible)\n\n"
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
                
                if not is_cheque:
                     return ChequeValidationResponse(
                        is_valid=False,
                        message="Groq AI analysis determined this is not a valid cheque.",
                        validated_data={}
                    )

                if groq_date and groq_amount is not None:
                     return ChequeValidationResponse(
                        is_valid=True,
                        message="Cheque validation successful (Groq AI).",
                        validated_data={
                            "extracted_date": groq_date,
                            "extracted_amount": float(groq_amount),
                        }
                    )
                else:
                    return ChequeValidationResponse(
                        is_valid=False,
                        message="Groq AI identified a cheque but could not clearly read the date or amount.",
                        validated_data={}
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
