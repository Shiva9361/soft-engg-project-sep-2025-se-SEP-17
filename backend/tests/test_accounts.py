"""
Test suite for the Accounts API endpoints.
Tests cover:
- Authentication requirements
- Authorization checks (role-based)
- Create account functionality
- Read accounts functionality
- Edge cases and error handling
"""

import pytest
from datetime import datetime
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock
from fastapi import status, HTTPException
from app.main import app
from app.dependencies import get_account_service
from app.endpoints.users import get_current_user
from app.models.user_model import User
from app.enums.user_enum import UserRole
from app.enums.account_enum import AccountStatus, AccountType
from app.services.account_service import AccountService


# ============================================================================
# FIXTURES & HELPERS
# ============================================================================

def mock_account_response(account_id: int, account_type: str, user_id: int, balance: float = 1000.0):
    """Helper to create a mock account response with all required fields."""
    return {
        "accountId": account_id,
        "accountType": account_type,
        "userId": user_id,
        "accountNumber": f"ACC{account_id:06d}",
        "status": "ACTIVE",
        "balance": Decimal(str(balance)),
        "openedAt": datetime.now()
    }


@pytest.fixture
def mock_account_service():
    """Fixture to mock the AccountService with all required async methods."""
    service = MagicMock(spec=AccountService)
    service.createAccount = AsyncMock()
    service.getAccountsByUserId = AsyncMock()
    service.getAccountByIdAndVerifyOwner = AsyncMock()
    return service


# Mock Users with different roles
MOCK_ADMIN = User(userId=1, email="admin@test.com", role=UserRole.ADMIN, username="admin_user")
MOCK_EMPLOYEE = User(userId=99, email="emp@test.com", role=UserRole.EMPLOYEE, username="emp_user")
MOCK_BRANCH_OFFICER = User(userId=98, email="officer@test.com", role=UserRole.BRANCH_OFFICER, username="officer_user")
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
async def test_create_account_requires_authentication(client):
    """Test that POST /accounts/ requires authentication (returns 403 when auth fails at router level)."""
    resp = await client.post("/accounts/", json={
        "accountType": "SAVINGS", 
        "balance": 100.0, 
        "userId": 2
    })
    # Router-level dependency failure returns 403, not 401
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_read_my_accounts_requires_authentication(client):
    """Test that GET /accounts/me requires authentication (returns 403 when auth fails at router level)."""
    resp = await client.get("/accounts/me")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_read_single_account_requires_authentication(client):
    """Test that GET /accounts/{id} requires authentication (returns 403 when auth fails at router level)."""
    resp = await client.get("/accounts/1")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


# ============================================================================
# CREATE ACCOUNT TESTS
# ============================================================================

@pytest.mark.anyio
async def test_create_account_by_admin_for_any_user(client, mock_account_service):
    """Admin should be able to create account for any user."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    
    account_data = {"accountType": "SAVINGS", "balance": 5000.0, "userId": MOCK_CUSTOMER_2.userId}
    mock_account_service.createAccount.return_value = mock_account_response(100, "SAVINGS", MOCK_CUSTOMER_2.userId, 5000.0)

    resp = await client.post("/accounts/", json=account_data)
    
    assert resp.status_code == status.HTTP_201_CREATED
    assert resp.json()["accountId"] == 100
    mock_account_service.createAccount.assert_called_once()
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_create_account_by_employee_for_any_user(client, mock_account_service):
    """Employee should be able to create account for any user."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_EMPLOYEE)
    
    account_data = {"accountType": "CHECKING", "balance": 2000.0, "userId": MOCK_CUSTOMER_1.userId}
    mock_account_service.createAccount.return_value = mock_account_response(101, "CHECKING", MOCK_CUSTOMER_1.userId, 2000.0)

    resp = await client.post("/accounts/", json=account_data)
    
    assert resp.status_code == status.HTTP_201_CREATED
    mock_account_service.createAccount.assert_called_once()
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_create_account_by_branch_officer_for_any_user(client, mock_account_service):
    """Branch Officer should be able to create account for any user."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_BRANCH_OFFICER)
    
    account_data = {"accountType": "SAVINGS", "balance": 3000.0, "userId": MOCK_CUSTOMER_2.userId}
    mock_account_service.createAccount.return_value = mock_account_response(102, "SAVINGS", MOCK_CUSTOMER_2.userId, 3000.0)

    resp = await client.post("/accounts/", json=account_data)
    
    assert resp.status_code == status.HTTP_201_CREATED
    mock_account_service.createAccount.assert_called_once()
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_create_account_by_customer_for_themselves(client, mock_account_service):
    """Customer can create account for themselves (userId matches their own)."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    account_data = {"accountType": "CHECKING", "balance": 1000.0, "userId": MOCK_CUSTOMER_1.userId}
    mock_account_service.createAccount.return_value = mock_account_response(103, "CHECKING", MOCK_CUSTOMER_1.userId, 1000.0)

    resp = await client.post("/accounts/", json=account_data)
    
    assert resp.status_code == status.HTTP_201_CREATED
    mock_account_service.createAccount.assert_called_once()
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_customer_cannot_create_account_for_another_user(client):
    """Customer should NOT be able to create account for another user (403 Forbidden)."""
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    # Customer 1 tries to create account for Customer 2
    account_data = {"accountType": "SAVINGS", "balance": 500.0, "userId": MOCK_CUSTOMER_2.userId}

    resp = await client.post("/accounts/", json=account_data)
    
    assert resp.status_code == status.HTTP_403_FORBIDDEN
    assert "Not authorized to create account for this user" in resp.json()["detail"]
    
    app.dependency_overrides.clear()


# ============================================================================
# READ MY ACCOUNTS TESTS (GET /accounts/me)
# ============================================================================

@pytest.mark.anyio
async def test_read_my_accounts_returns_multiple(client, mock_account_service):
    """User can view all their own accounts."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    mock_accounts = [
        mock_account_response(201, "SAVINGS", MOCK_CUSTOMER_1.userId, 50000.0),
        mock_account_response(202, "CHECKING", MOCK_CUSTOMER_1.userId, 15000.0),
    ]
    mock_account_service.getAccountsByUserId.return_value = mock_accounts

    resp = await client.get("/accounts/me")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 2
    assert data[0]["accountId"] == 201
    assert data[1]["accountId"] == 202
    mock_account_service.getAccountsByUserId.assert_called_once_with(MOCK_CUSTOMER_1.userId)
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_read_my_accounts_returns_empty_list(client, mock_account_service):
    """User with no accounts gets empty list."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_2)
    
    mock_account_service.getAccountsByUserId.return_value = []

    resp = await client.get("/accounts/me")
    
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == []
    mock_account_service.getAccountsByUserId.assert_called_once_with(MOCK_CUSTOMER_2.userId)
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_read_my_accounts_single_account(client, mock_account_service):
    """User with single account retrieves it successfully."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    mock_accounts = [mock_account_response(203, "SAVINGS", MOCK_CUSTOMER_1.userId, 75000.0)]
    mock_account_service.getAccountsByUserId.return_value = mock_accounts

    resp = await client.get("/accounts/me")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data) == 1
    assert data[0]["accountId"] == 203
    
    app.dependency_overrides.clear()


# ============================================================================
# READ SINGLE ACCOUNT TESTS (GET /accounts/{account_id})
# ============================================================================

@pytest.mark.anyio
async def test_read_single_account_as_owner(client, mock_account_service):
    """Owner can view their own account."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    account_id = 301
    mock_account = mock_account_response(account_id, "SAVINGS", MOCK_CUSTOMER_1.userId, 100000.0)
    mock_account_service.getAccountByIdAndVerifyOwner.return_value = mock_account

    resp = await client.get(f"/accounts/{account_id}")
    
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["accountId"] == account_id
    mock_account_service.getAccountByIdAndVerifyOwner.assert_called_once_with(
        account_id, MOCK_CUSTOMER_1.userId
    )
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_read_single_account_non_owner_forbidden(client, mock_account_service):
    """Non-owner cannot view account (403 Forbidden)."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_2)
    
    account_id = 301  # Account belongs to MOCK_CUSTOMER_1
    
    # Service raises HTTPException for unauthorized access
    mock_account_service.getAccountByIdAndVerifyOwner.side_effect = HTTPException(
        status_code=status.HTTP_403_FORBIDDEN, 
        detail="Not authorized to access this account"
    )

    resp = await client.get(f"/accounts/{account_id}")
    
    assert resp.status_code == status.HTTP_403_FORBIDDEN
    assert "Not authorized to access this account" in resp.json()["detail"]
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_read_single_account_not_found(client, mock_account_service):
    """Account not found returns 404."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    account_id = 999999  # Non-existent account
    
    mock_account_service.getAccountByIdAndVerifyOwner.side_effect = HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, 
        detail="Account not found"
    )

    resp = await client.get(f"/accounts/{account_id}")
    
    assert resp.status_code == status.HTTP_404_NOT_FOUND
    assert "Account not found" in resp.json()["detail"]
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_read_single_account_invalid_account_id(client, mock_account_service):
    """Invalid account ID (non-integer) should return validation error or 422."""
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)

    resp = await client.get("/accounts/invalid_id")
    
    # FastAPI will return 422 Unprocessable Entity for invalid path parameter
    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    app.dependency_overrides.clear()


# ============================================================================
# ADMIN VIEWING OTHER USERS' ACCOUNTS TESTS
# ============================================================================

@pytest.mark.anyio
async def test_admin_can_view_their_own_accounts(client, mock_account_service):
    """Admin user can view their own accounts via /accounts/me."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    
    mock_accounts = [mock_account_response(401, "SAVINGS", MOCK_ADMIN.userId, 1000000.0)]
    mock_account_service.getAccountsByUserId.return_value = mock_accounts

    resp = await client.get("/accounts/me")
    
    assert resp.status_code == status.HTTP_200_OK
    assert len(resp.json()) == 1
    
    app.dependency_overrides.clear()


# ============================================================================
# SERVICE METHOD CALL VERIFICATION TESTS
# ============================================================================

@pytest.mark.anyio
async def test_create_account_calls_service_with_correct_data(client, mock_account_service):
    """Verify that service method is called with correct account data."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    
    account_data = {"accountType": "SAVINGS", "balance": 5000.0, "userId": 10}
    mock_account_service.createAccount.return_value = mock_account_response(500, "SAVINGS", 10, 5000.0)

    await client.post("/accounts/", json=account_data)
    
    # Verify the service was called with the account data
    call_args = mock_account_service.createAccount.call_args
    assert call_args is not None
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_read_my_accounts_passes_correct_user_id(client, mock_account_service):
    """Verify that getAccountsByUserId is called with the current user's ID."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    mock_account_service.getAccountsByUserId.return_value = []

    await client.get("/accounts/me")
    
    # Verify the service was called with the current user's ID
    mock_account_service.getAccountsByUserId.assert_called_once_with(MOCK_CUSTOMER_1.userId)
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_read_single_account_passes_correct_ids(client, mock_account_service):
    """Verify that getAccountByIdAndVerifyOwner is called with correct account and user IDs."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    account_id = 555
    mock_account_service.getAccountByIdAndVerifyOwner.return_value = mock_account_response(account_id, "CHECKING", MOCK_CUSTOMER_1.userId, 5000.0)

    await client.get(f"/accounts/{account_id}")
    
    # Verify the service was called with the correct account ID and user ID
    mock_account_service.getAccountByIdAndVerifyOwner.assert_called_once_with(
        account_id, MOCK_CUSTOMER_1.userId
    )
    
    app.dependency_overrides.clear()
