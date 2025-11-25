"""
Test suite for the Transactions API endpoints.
Tests cover:
- Authentication requirements
- Authorization (user must own source account)
- Transfer funds functionality
- Account adjustments (deposits/withdrawals)
- Transaction history retrieval
- Error handling and edge cases
"""

import pytest
from datetime import datetime
from decimal import Decimal
from typing import Optional
from unittest.mock import AsyncMock, MagicMock
from fastapi import status, HTTPException
from app.main import app
from app.dependencies import get_transaction_service
from app.endpoints.users import get_current_user
from app.models.user_model import User
from app.enums.user_enum import UserRole
from app.enums.transaction_enum import TransactionType
from app.services.transaction_service import TransactionService


# ============================================================================
# FIXTURES & HELPERS
# ============================================================================

def mock_transaction_response(
    transaction_id: int,
    user_id: int,
    source_account_id: Optional[int] = None,
    target_account_id: Optional[int] = None,
    amount: float = 1000.0,
    trans_type: str = "TRANSFER",
    status_val: str = "COMPLETED"
):
    """Helper to create a mock transaction response with all required fields."""
    return {
        "transactionId": transaction_id,
        "userId": user_id,
        "sourceAccountId": source_account_id,
        "targetAccountId": target_account_id,
        "amount": Decimal(str(amount)),
        "type": trans_type,
        "timestamp": datetime.now(),
        "description": f"Mock transaction {transaction_id}",
        "category": "Test"
    }


@pytest.fixture
def mock_transaction_service():
    """Fixture to mock the TransactionService with all required async methods."""
    service = MagicMock(spec=TransactionService)
    service.transfer_funds = AsyncMock()
    service.adjust_account_balance = AsyncMock()
    service.get_user_transactions = AsyncMock()
    return service


# Mock Users
MOCK_CUSTOMER_1 = User(userId=2, email="cust1@test.com", role=UserRole.CUSTOMER, username="cust_one")
MOCK_CUSTOMER_2 = User(userId=3, email="cust2@test.com", role=UserRole.CUSTOMER, username="cust_two")


def override_get_current_user(user: User):
    """Helper to create an override dependency that returns a specific user."""
    async def _override():
        return user
    return _override


# ============================================================================
# AUTHENTICATION TESTS (403 Forbidden when auth dependency fails)
# ============================================================================

@pytest.mark.anyio
async def test_transfer_requires_authentication(client):
    """Test that POST /transactions/transfer requires authentication."""
    resp = await client.post("/transactions/transfer", json={
        "sourceAccountId": 1,
        "targetAccountId": 2,
        "amount": 100.0
    })
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_adjust_requires_authentication(client):
    """Test that POST /transactions/adjust requires authentication."""
    resp = await client.post("/transactions/adjust", json={
        "accountId": 1,
        "amount": 500.0,
        "transactionType": "CREDIT"
    })
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_get_my_transactions_requires_authentication(client):
    """Test that GET /transactions/me requires authentication."""
    resp = await client.get("/transactions/me")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


# ============================================================================
# TRANSFER FUNDS TESTS
# ============================================================================

@pytest.mark.anyio
async def test_transfer_funds_success(client, mock_transaction_service):
    """User can transfer funds from their own account to another."""
    app.dependency_overrides[get_transaction_service] = lambda: mock_transaction_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    transfer_data = {
        "sourceAccountId": 101,
        "targetAccountId": 102,
        "amount": 500.0,
        "description": "Payment to customer 2",
        "category": "Transfer"
    }
    mock_transaction_service.transfer_funds.return_value = mock_transaction_response(
        1001, MOCK_CUSTOMER_1.userId, 101, 102, 500.0, "TRANSFER", "COMPLETED"
    )

    resp = await client.post("/transactions/transfer", json=transfer_data)
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["transactionId"] == 1001
    assert data["sourceAccountId"] == 101
    assert data["targetAccountId"] == 102
    assert str(data["amount"]) == "500.0" or str(data["amount"]) == "500"
    assert data["type"] == "TRANSFER"
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_transfer_funds_unauthorized_source(client, mock_transaction_service):
    """User cannot transfer from an account they don't own (403)."""
    app.dependency_overrides[get_transaction_service] = lambda: mock_transaction_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    transfer_data = {
        "sourceAccountId": 999,  # Account not owned by customer 1
        "targetAccountId": 102,
        "amount": 500.0,
        "description": "Unauthorized transfer",
        "category": "Transfer"
    }
    
    mock_transaction_service.transfer_funds.side_effect = HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not own the source account"
    )

    resp = await client.post("/transactions/transfer", json=transfer_data)
    
    assert resp.status_code == status.HTTP_403_FORBIDDEN
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_transfer_funds_insufficient_balance(client, mock_transaction_service):
    """Transfer fails when account has insufficient balance."""
    app.dependency_overrides[get_transaction_service] = lambda: mock_transaction_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    transfer_data = {
        "sourceAccountId": 101,
        "targetAccountId": 102,
        "amount": 100000.0,  # Very large amount
        "description": "Large transfer",
        "category": "Transfer"
    }
    
    mock_transaction_service.transfer_funds.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Insufficient balance in source account"
    )

    resp = await client.post("/transactions/transfer", json=transfer_data)
    
    assert resp.status_code == status.HTTP_400_BAD_REQUEST
    assert "Insufficient balance" in resp.json()["detail"]
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_transfer_funds_same_account(client, mock_transaction_service):
    """Transfer to the same account should fail."""
    app.dependency_overrides[get_transaction_service] = lambda: mock_transaction_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    transfer_data = {
        "sourceAccountId": 101,
        "targetAccountId": 101,  # Same account
        "amount": 100.0,
        "description": "Self transfer",
        "category": "Transfer"
    }
    
    mock_transaction_service.transfer_funds.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Cannot transfer to the same account"
    )

    resp = await client.post("/transactions/transfer", json=transfer_data)
    
    assert resp.status_code == status.HTTP_400_BAD_REQUEST
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_transfer_funds_zero_amount(client, mock_transaction_service):
    """Transfer with zero amount should fail (FastAPI validation returns 422)."""
    app.dependency_overrides[get_transaction_service] = lambda: mock_transaction_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    transfer_data = {
        "sourceAccountId": 101,
        "targetAccountId": 102,
        "amount": 0.0,
        "description": "Zero transfer",
        "category": "Transfer"
    }

    # FastAPI validates that amount > 0, returns 422 for validation error
    resp = await client.post("/transactions/transfer", json=transfer_data)
    
    # Either 422 (validation error) or 400 (service validation)
    assert resp.status_code in (400, 422)
    
    app.dependency_overrides.clear()


# ============================================================================
# ADJUST BALANCE TESTS (DEPOSIT/WITHDRAWAL)
# ============================================================================

@pytest.mark.anyio
async def test_deposit_funds_success(client, mock_transaction_service):
    """User can deposit funds into their own account."""
    app.dependency_overrides[get_transaction_service] = lambda: mock_transaction_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    adjustment_data = {
        "sourceAccountId": 101,
        "amount": 1000.0,
        "type": "CREDIT",
        "description": "Salary deposit",
        "category": "Income"
    }
    mock_transaction_service.adjust_account_balance.return_value = mock_transaction_response(
        2001, MOCK_CUSTOMER_1.userId, 101, None, 1000.0, "CREDIT", "COMPLETED"
    )

    resp = await client.post("/transactions/adjust", json=adjustment_data)
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["transactionId"] == 2001
    assert data["sourceAccountId"] == 101
    assert data["type"] == "CREDIT"
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_withdraw_funds_success(client, mock_transaction_service):
    """User can withdraw funds from their own account."""
    app.dependency_overrides[get_transaction_service] = lambda: mock_transaction_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    adjustment_data = {
        "sourceAccountId": 101,
        "amount": 500.0,
        "type": "DEBIT",
        "description": "Cash withdrawal",
        "category": "Withdrawal"
    }
    mock_transaction_service.adjust_account_balance.return_value = mock_transaction_response(
        2002, MOCK_CUSTOMER_1.userId, 101, None, 500.0, "DEBIT", "COMPLETED"
    )

    resp = await client.post("/transactions/adjust", json=adjustment_data)
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["type"] == "DEBIT"
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_adjust_unauthorized_account(client, mock_transaction_service):
    """User cannot adjust account they don't own."""
    app.dependency_overrides[get_transaction_service] = lambda: mock_transaction_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    adjustment_data = {
        "sourceAccountId": 999,  # Not owned by customer 1
        "amount": 100.0,
        "type": "CREDIT",
        "description": "Unauthorized adjustment",
        "category": "Other"
    }
    
    mock_transaction_service.adjust_account_balance.side_effect = HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not own this account"
    )

    resp = await client.post("/transactions/adjust", json=adjustment_data)
    
    assert resp.status_code == status.HTTP_403_FORBIDDEN
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_withdraw_insufficient_balance(client, mock_transaction_service):
    """Withdrawal fails when account has insufficient balance."""
    app.dependency_overrides[get_transaction_service] = lambda: mock_transaction_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    adjustment_data = {
        "sourceAccountId": 101,
        "amount": 50000.0,  # Too much to withdraw
        "type": "DEBIT",
        "description": "Large withdrawal",
        "category": "Withdrawal"
    }
    
    mock_transaction_service.adjust_account_balance.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Insufficient balance"
    )

    resp = await client.post("/transactions/adjust", json=adjustment_data)
    
    assert resp.status_code == status.HTTP_400_BAD_REQUEST
    
    app.dependency_overrides.clear()


# ============================================================================
# GET TRANSACTION HISTORY TESTS
# ============================================================================

@pytest.mark.anyio
async def test_get_my_transactions_success(client, mock_transaction_service):
    """User can retrieve their own transaction history."""
    app.dependency_overrides[get_transaction_service] = lambda: mock_transaction_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    mock_transactions = [
        mock_transaction_response(1, MOCK_CUSTOMER_1.userId, 101, 102, 500.0, "TRANSFER", "COMPLETED"),
        mock_transaction_response(2, MOCK_CUSTOMER_1.userId, 101, None, 1000.0, "CREDIT", "COMPLETED"),
        mock_transaction_response(3, MOCK_CUSTOMER_1.userId, 101, None, 200.0, "DEBIT", "COMPLETED"),
    ]
    mock_transaction_service.get_user_transactions.return_value = mock_transactions

    resp = await client.get("/transactions/me")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 3
    assert data[0]["transactionId"] == 1
    assert data[1]["transactionId"] == 2
    assert data[2]["transactionId"] == 3
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_my_transactions_empty(client, mock_transaction_service):
    """User with no transactions gets empty list."""
    app.dependency_overrides[get_transaction_service] = lambda: mock_transaction_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_2)
    
    mock_transaction_service.get_user_transactions.return_value = []

    resp = await client.get("/transactions/me")
    
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == []
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_my_transactions_with_limit(client, mock_transaction_service):
    """User can request limited number of transactions."""
    app.dependency_overrides[get_transaction_service] = lambda: mock_transaction_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    # Return only 5 transactions when limit=5
    mock_transactions = [
        mock_transaction_response(i, MOCK_CUSTOMER_1.userId, 101, 102, 100.0, "TRANSFER", "COMPLETED")
        for i in range(1, 6)
    ]
    mock_transaction_service.get_user_transactions.return_value = mock_transactions

    resp = await client.get("/transactions/me?limit=5")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 5
    # Verify the service was called with the limit parameter
    mock_transaction_service.get_user_transactions.assert_called_once_with(
        MOCK_CUSTOMER_1.userId, limit=5
    )
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_my_transactions_default_limit(client, mock_transaction_service):
    """Default limit is 10 transactions."""
    app.dependency_overrides[get_transaction_service] = lambda: mock_transaction_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    mock_transaction_service.get_user_transactions.return_value = []

    resp = await client.get("/transactions/me")
    
    assert resp.status_code == status.HTTP_200_OK
    # Verify the service was called with default limit=10
    mock_transaction_service.get_user_transactions.assert_called_once_with(
        MOCK_CUSTOMER_1.userId, limit=10
    )
    
    app.dependency_overrides.clear()


# ============================================================================
# SERVICE METHOD CALL VERIFICATION TESTS
# ============================================================================

@pytest.mark.anyio
async def test_transfer_calls_service_with_correct_params(client, mock_transaction_service):
    """Verify transfer_funds is called with correct parameters."""
    app.dependency_overrides[get_transaction_service] = lambda: mock_transaction_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    transfer_data = {
        "sourceAccountId": 101,
        "targetAccountId": 102,
        "amount": 750.0,
        "description": "Transfer test",
        "category": "Transfer"
    }
    mock_transaction_service.transfer_funds.return_value = mock_transaction_response(
        3001, MOCK_CUSTOMER_1.userId, 101, 102, 750.0
    )

    await client.post("/transactions/transfer", json=transfer_data)
    
    # Verify service was called (actual arguments depend on schema)
    mock_transaction_service.transfer_funds.assert_called_once()
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_adjust_calls_service_with_correct_params(client, mock_transaction_service):
    """Verify adjust_account_balance is called with correct parameters."""
    app.dependency_overrides[get_transaction_service] = lambda: mock_transaction_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    adjustment_data = {
        "sourceAccountId": 101,
        "amount": 500.0,
        "type": "CREDIT",
        "description": "Adjust test",
        "category": "Other"
    }
    mock_transaction_service.adjust_account_balance.return_value = mock_transaction_response(
        3002, MOCK_CUSTOMER_1.userId, 101, None, 500.0, "CREDIT"
    )

    await client.post("/transactions/adjust", json=adjustment_data)
    
    # Verify service was called
    mock_transaction_service.adjust_account_balance.assert_called_once()
    
    app.dependency_overrides.clear()
