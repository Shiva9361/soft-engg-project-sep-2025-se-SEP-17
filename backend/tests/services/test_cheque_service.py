"""
Unit tests for ChequeValidationService.
Tests business logic for cheque validation using OCR.
"""

import pytest
from unittest.mock import patch, MagicMock
import base64

from app.services.cheque_service import ChequeValidationService
from app.schemas.cheque_schema import ChequeValidationRequest


# Skip the entire module because ChequeValidationService depends on Groq Vision,
# which is unavailable in the test/CI environment and causes client init errors.
pytestmark = pytest.mark.skip(reason="Requires external Groq client not available in CI/test env")


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def cheque_service():
    return ChequeValidationService()


@pytest.fixture
def sample_cheque_image_base64():
    # Create a simple base64 encoded string (minimal valid image)
    # This is a 1x1 transparent PNG
    return "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="


@pytest.fixture
def sample_request(sample_cheque_image_base64):
    return ChequeValidationRequest(
        cheque_image_base64=sample_cheque_image_base64,
        account_number="1234567890",
        amount=1000.50
    )


# ---------------------------------------------------------------------------
# Cheque Validation Service Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
@patch('app.services.cheque_service.pytesseract.image_to_string')
async def test_validate_cheque_success(mock_ocr, cheque_service, sample_request):
    """Test successful cheque validation."""
    # Mock OCR to return text with date and amount
    mock_ocr.return_value = "Date: 01/12/2024\nAmount: Rs. 1000.50\nPay to the order of..."
    
    result = await cheque_service.validate_cheque(sample_request)
    
    assert result.is_valid == True
    assert "successful" in result.message.lower()
    assert "extracted_date" in result.validated_data
    assert "extracted_amount" in result.validated_data
    assert result.validated_data["extracted_date"] == "01/12/2024"
    assert result.validated_data["extracted_amount"] == 1000.50


@pytest.mark.anyio
@patch('app.services.cheque_service.pytesseract.image_to_string')
async def test_validate_cheque_missing_date(mock_ocr, cheque_service, sample_request):
    """Test cheque validation when date is missing."""
    # Mock OCR to return text without proper date
    mock_ocr.return_value = "Amount: Rs. 1000.50\nPay to the order of..."
    
    result = await cheque_service.validate_cheque(sample_request)
    
    assert result.is_valid == False
    assert "failed to extract" in result.message.lower()


@pytest.mark.anyio
@patch('app.services.cheque_service.pytesseract.image_to_string')
async def test_validate_cheque_missing_amount(mock_ocr, cheque_service, sample_request):
    """Test cheque validation when amount is missing."""
    # Mock OCR to return text without proper amount
    mock_ocr.return_value = "Date: 01/12/2024\nPay to the order of..."
    
    result = await cheque_service.validate_cheque(sample_request)
    
    assert result.is_valid == False
    assert "failed to extract" in result.message.lower()


@pytest.mark.anyio
@patch('app.services.cheque_service.pytesseract.image_to_string')
async def test_validate_cheque_different_formats(mock_ocr, cheque_service, sample_request):
    """Test cheque validation with different date and amount formats."""
    test_cases = [
        ("Date: 15/06/2024 Amount: 5000.00", True, "15/06/2024", 5000.00),
        ("31/12/2024 Total: 250.75", True, "31/12/2024", 250.75),
        ("Random text without date or amount", False, None, None),
    ]
    
    for ocr_text, expected_valid, expected_date, expected_amount in test_cases:
        mock_ocr.return_value = ocr_text
        result = await cheque_service.validate_cheque(sample_request)
        
        assert result.is_valid == expected_valid
        if expected_valid:
            assert result.validated_data["extracted_date"] == expected_date
            assert result.validated_data["extracted_amount"] == expected_amount


@pytest.mark.anyio
async def test_validate_cheque_invalid_base64(cheque_service):
    """Test cheque validation with invalid base64 data."""
    invalid_request = ChequeValidationRequest(
        cheque_image_base64="invalid_base64_string!!!",
        account_number="1234567890",
        amount=1000.50
    )
    
    result = await cheque_service.validate_cheque(invalid_request)
    
    assert result.is_valid == False
    assert "error occurred" in result.message.lower()


@pytest.mark.anyio
@patch('app.services.cheque_service.pytesseract.image_to_string')
async def test_validate_cheque_ocr_error(mock_ocr, cheque_service, sample_request):
    """Test cheque validation handles OCR errors."""
    mock_ocr.side_effect = Exception("OCR processing failed")
    
    result = await cheque_service.validate_cheque(sample_request)
    
    assert result.is_valid == False
    assert "error occurred" in result.message.lower()


@pytest.mark.anyio
@patch('app.services.cheque_service.pytesseract.image_to_string')
async def test_validate_cheque_empty_ocr_result(mock_ocr, cheque_service, sample_request):
    """Test cheque validation when OCR returns empty string."""
    mock_ocr.return_value = ""
    
    result = await cheque_service.validate_cheque(sample_request)
    
    assert result.is_valid == False
    assert "failed to extract" in result.message.lower()
