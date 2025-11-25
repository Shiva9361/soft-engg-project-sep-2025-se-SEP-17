"""
Test suite for the Cheque Validation API endpoint.
Tests cover:
- Cheque validation with valid data
- Invalid cheque detection
- Authentication requirements
- Service verification
"""

import pytest
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock
from fastapi import status

from app.main import app
from app.dependencies import get_cheque_validation_service
from app.endpoints.users import get_current_user
from app.models.user_model import User
from app.enums.user_enum import UserRole
from app.services.cheque_service import ChequeValidationService


# ---------------------------------------------------------------------------
# Helpers & Fixtures
# ---------------------------------------------------------------------------

def mock_valid_cheque_response():
    return {
        "is_valid": True,
        "message": "Cheque is valid and can be processed",
        "validated_data": {
            "account_number": "1234567890",
            "amount": 5000.00,
            "date": "2025-11-25",
            "payee_name": "John Doe",
            "bank_name": "Test Bank",
            "ifsc_code": "TEST0001234"
        }
    }


def mock_invalid_cheque_response(reason: str = "Invalid signature"):
    return {
        "is_valid": False,
        "message": f"Cheque validation failed: {reason}",
        "validated_data": None
    }


@pytest.fixture
def mock_cheque_service():
    svc = MagicMock(spec=ChequeValidationService)
    svc.validate_cheque = AsyncMock()
    return svc


# Mock users
MOCK_CUSTOMER = User(userId=1, email="customer@test.com", role=UserRole.CUSTOMER, username="customer_user", createdAt=datetime.now())
MOCK_EMPLOYEE = User(userId=2, email="employee@test.com", role=UserRole.EMPLOYEE, username="employee_user", createdAt=datetime.now())


def override_get_current_user(user: User):
    async def _override():
        return user
    return _override


# ---------------------------------------------------------------------------
# Authentication Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_validate_cheque_requires_authentication(client):
    """Test that cheque validation endpoint requires authentication."""
    resp = await client.post("/cheque/validate", json={
        "cheque_image_base64": "base64_encoded_image_data",
        "account_number": "1234567890",
        "amount": 5000.00
    })
    assert resp.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# Cheque Validation Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_validate_cheque_success(client, mock_cheque_service):
    """Test successful cheque validation."""
    app.dependency_overrides[get_cheque_validation_service] = lambda: mock_cheque_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_cheque_service.validate_cheque.return_value = mock_valid_cheque_response()
    
    resp = await client.post("/cheque/validate", json={
        "cheque_image_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",
        "account_number": "1234567890",
        "amount": 5000.00
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["is_valid"] is True
    assert "Cheque is valid" in data["message"]
    assert data["validated_data"]["account_number"] == "1234567890"
    assert data["validated_data"]["amount"] == 5000.00
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_validate_cheque_invalid_signature(client, mock_cheque_service):
    """Test cheque validation with invalid signature."""
    app.dependency_overrides[get_cheque_validation_service] = lambda: mock_cheque_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_cheque_service.validate_cheque.return_value = mock_invalid_cheque_response("Invalid signature")
    
    resp = await client.post("/cheque/validate", json={
        "cheque_image_base64": "invalid_base64_data",
        "account_number": "1234567890",
        "amount": 5000.00
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["is_valid"] is False
    assert "Invalid signature" in data["message"]
    assert data["validated_data"] is None
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_validate_cheque_amount_mismatch(client, mock_cheque_service):
    """Test cheque validation with amount mismatch."""
    app.dependency_overrides[get_cheque_validation_service] = lambda: mock_cheque_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_cheque_service.validate_cheque.return_value = mock_invalid_cheque_response("Amount mismatch")
    
    resp = await client.post("/cheque/validate", json={
        "cheque_image_base64": "base64_cheque_data",
        "account_number": "1234567890",
        "amount": 10000.00
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["is_valid"] is False
    assert "Amount mismatch" in data["message"]
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_validate_cheque_account_mismatch(client, mock_cheque_service):
    """Test cheque validation with account number mismatch."""
    app.dependency_overrides[get_cheque_validation_service] = lambda: mock_cheque_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_cheque_service.validate_cheque.return_value = mock_invalid_cheque_response("Account number mismatch")
    
    resp = await client.post("/cheque/validate", json={
        "cheque_image_base64": "base64_cheque_data",
        "account_number": "9999999999",
        "amount": 5000.00
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["is_valid"] is False
    assert "Account number mismatch" in data["message"]
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_validate_cheque_employee_access(client, mock_cheque_service):
    """Test that employees can validate cheques."""
    app.dependency_overrides[get_cheque_validation_service] = lambda: mock_cheque_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_EMPLOYEE)
    
    mock_cheque_service.validate_cheque.return_value = mock_valid_cheque_response()
    
    resp = await client.post("/cheque/validate", json={
        "cheque_image_base64": "base64_cheque_data",
        "account_number": "1234567890",
        "amount": 5000.00
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["is_valid"] is True
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_validate_cheque_service_called_correctly(client, mock_cheque_service):
    """Test that cheque validation service is called with correct parameters."""
    app.dependency_overrides[get_cheque_validation_service] = lambda: mock_cheque_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_cheque_service.validate_cheque.return_value = mock_valid_cheque_response()
    
    resp = await client.post("/cheque/validate", json={
        "cheque_image_base64": "test_base64_data",
        "account_number": "1234567890",
        "amount": 7500.00
    })
    
    assert resp.status_code == status.HTTP_200_OK
    
    # Verify service was called with request object
    call_args = mock_cheque_service.validate_cheque.call_args[0][0]
    assert call_args.cheque_image_base64 == "test_base64_data"
    assert call_args.account_number == "1234567890"
    assert call_args.amount == 7500.00
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_validate_cheque_missing_fields(client, mock_cheque_service):
    """Test cheque validation with missing required fields."""
    app.dependency_overrides[get_cheque_validation_service] = lambda: mock_cheque_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    resp = await client.post("/cheque/validate", json={
        "account_number": "1234567890"
        # Missing cheque_image_base64 and amount
    })
    
    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_validate_cheque_with_validated_data(client, mock_cheque_service):
    """Test that validated data includes all expected fields."""
    app.dependency_overrides[get_cheque_validation_service] = lambda: mock_cheque_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_cheque_service.validate_cheque.return_value = mock_valid_cheque_response()
    
    resp = await client.post("/cheque/validate", json={
        "cheque_image_base64": "base64_data",
        "account_number": "1234567890",
        "amount": 5000.00
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    validated = data["validated_data"]
    assert "account_number" in validated
    assert "amount" in validated
    assert "date" in validated
    assert "payee_name" in validated
    assert "bank_name" in validated
    assert "ifsc_code" in validated
    
    app.dependency_overrides.clear()
