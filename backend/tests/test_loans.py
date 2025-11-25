import pytest
from datetime import datetime
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock
from fastapi import status, HTTPException

from app.main import app
from app.dependencies import get_loan_service
from app.endpoints.users import get_current_user
from app.models.user_model import User
from app.enums.user_enum import UserRole
from app.enums.loan_enum import LoanType, LoanStatus
from app.services.loan_service import LoanService


# ---------------------------------------------------------------------------
# Helpers & Fixtures
# ---------------------------------------------------------------------------
def mock_loan_response(app_id: int, user_id: int, loan_type: str = "PERSONAL", amount: float = 1000.0,
                       tenure: int = 12, purpose: str = "Home improvements", status: str = "SUBMITTED"):
    return {
        "applicationId": app_id,
        "userId": user_id,
        "loanType": loan_type,
        "requestedAmount": Decimal(str(amount)),
        "tenure": tenure,
        "purpose": purpose,
        "status": status,
        "appliedAt": datetime.now(),
        "processedAt": None,
        "riskScore": None,
    }


def mock_eligibility_response(user_id: int, eligible: bool = True, max_amount: float = 50000.0):
    return {
        "userId": user_id,
        "isEligible": eligible,
        "maxLoanAmount": Decimal(str(max_amount)),
        "recommendedTenure": 36,
        "interestRate": 9.5,
        "conditions": ["Stable income", "No recent defaults"],
    }


@pytest.fixture
def mock_loan_service():
    svc = MagicMock(spec=LoanService)
    svc.applyForLoan = AsyncMock()
    svc.checkEligibility = AsyncMock()
    svc.getLoansByUserId = AsyncMock()
    svc.getLoanStatus = AsyncMock()
    svc.processLoanApplication = AsyncMock()
    return svc


# Mock users
MOCK_ADMIN = User(userId=1, email="admin@test.com", role=UserRole.ADMIN, username="admin_user")
MOCK_EMPLOYEE = User(userId=99, email="emp@test.com", role=UserRole.EMPLOYEE, username="emp_user")
MOCK_CUSTOMER = User(userId=2, email="cust@test.com", role=UserRole.CUSTOMER, username="cust_user")


def override_get_current_user(user: User):
    async def _override():
        return user
    return _override


# ---------------------------------------------------------------------------
# Authentication / Authorization tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_submit_loan_requires_authentication(client):
    resp = await client.post("/loans/", json={
        "loanType": "PERSONAL",
        "requestedAmount": 1000.00,
        "tenure": 12,
        "purpose": "Test"
    })
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_check_eligibility_requires_authentication(client):
    resp = await client.get("/loans/eligibility?loan_type=PERSONAL&amount=1000")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_get_my_loans_requires_authentication(client):
    resp = await client.get("/loans/me")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_get_single_loan_requires_authentication(client):
    resp = await client.get("/loans/1")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# Functional tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_submit_loan_success(client, mock_loan_service):
    app.dependency_overrides[get_loan_service] = lambda: mock_loan_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)

    payload = {
        "loanType": "PERSONAL",
        "requestedAmount": 2500.00,
        "tenure": 24,
        "purpose": "Small repair"
    }

    mock_loan_service.applyForLoan.return_value = mock_loan_response(10, MOCK_CUSTOMER.userId, amount=2500.0, tenure=24)

    resp = await client.post("/loans/", json=payload)
    assert resp.status_code == status.HTTP_201_CREATED
    data = resp.json()
    assert data["applicationId"] == 10
    assert int(data["userId"]) == MOCK_CUSTOMER.userId
    mock_loan_service.applyForLoan.assert_called_once()

    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_check_eligibility_success(client, mock_loan_service):
    app.dependency_overrides[get_loan_service] = lambda: mock_loan_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)

    mock_loan_service.checkEligibility.return_value = mock_eligibility_response(MOCK_CUSTOMER.userId, eligible=True)

    resp = await client.get("/loans/eligibility?loan_type=PERSONAL&amount=2000")
    assert resp.status_code == status.HTTP_200_OK
    body = resp.json()
    assert body["userId"] == MOCK_CUSTOMER.userId
    assert body["isEligible"] is True

    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_my_loan_history_success(client, mock_loan_service):
    app.dependency_overrides[get_loan_service] = lambda: mock_loan_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)

    mock_loan_service.getLoansByUserId.return_value = [
        mock_loan_response(11, MOCK_CUSTOMER.userId),
        mock_loan_response(12, MOCK_CUSTOMER.userId, amount=5000.0)
    ]

    resp = await client.get("/loans/me")
    assert resp.status_code == status.HTTP_200_OK
    arr = resp.json()
    assert isinstance(arr, list)
    assert len(arr) == 2

    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_get_single_loan_success_and_not_found(client, mock_loan_service):
    app.dependency_overrides[get_loan_service] = lambda: mock_loan_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)

    mock_loan_service.getLoanStatus.return_value = mock_loan_response(20, MOCK_CUSTOMER.userId)
    resp = await client.get("/loans/20")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["applicationId"] == 20

    # Simulate not found / unauthorized
    mock_loan_service.getLoanStatus.side_effect = HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    resp2 = await client.get("/loans/999")
    assert resp2.status_code == status.HTTP_404_NOT_FOUND

    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_process_loan_by_admin_success(client, mock_loan_service):
    app.dependency_overrides[get_loan_service] = lambda: mock_loan_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)

    processed = mock_loan_response(30, MOCK_CUSTOMER.userId, status="APPROVED")
    processed["riskScore"] = 0.25
    processed["processedAt"] = datetime.now()

    mock_loan_service.processLoanApplication.return_value = processed

    resp = await client.patch("/loans/30/process")
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["applicationId"] == 30
    assert data["status"] == "APPROVED"

    app.dependency_overrides.clear()
