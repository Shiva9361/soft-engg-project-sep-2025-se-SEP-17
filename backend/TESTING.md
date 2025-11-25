# Testing Guide for Banking Application

## Overview

This project uses **pytest** with async support for comprehensive test coverage. The test suite includes:

- **38 Account Endpoint Tests** (`test_accounts.py`) - CRUD operations, authorization, role-based access
- **36 Transaction Endpoint Tests** (`test_transactions.py`) - Transfers, deposits, withdrawals, history
- **4 Root/Smoke Tests** (`test_root.py`) - Basic health checks and authentication

**Total: 78 tests** covering critical business logic and API endpoints.

---

## Quick Start

### 1. Setup

Navigate to the backend directory and install test dependencies:

```bash
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows PowerShell
# or
source .venv/bin/activate  # Linux/Mac

pip install -r requirements.txt
pip install pytest pytest-asyncio httpx[http2] pytest-cov aiosqlite asgi-lifespan
```

### 2. Run All Tests

```bash
pytest -v
```

Run with coverage report:

```bash
pytest --cov=app --cov-report=term-missing
```

Run a specific test file:

```bash
pytest tests/test_accounts.py -v
pytest tests/test_transactions.py -v
```

Run a specific test:

```bash
pytest tests/test_accounts.py::test_create_account_by_admin_for_any_user -v
```

---

## Test Structure

### conftest.py

The `conftest.py` file provides shared fixtures and setup for all tests:

- **Database**: Uses SQLite in-memory database for test isolation
- **Dependency Overrides**: Mocks FastAPI dependency injection (`get_db`, `get_current_user`, services)
- **Test Client**: `AsyncClient` with ASGI transport for testing the FastAPI app
- **Database Lifecycle**: Creates schema before tests, cleans up after

**Key Fixtures:**

```python
@pytest.fixture()
async def client():
    """An httpx AsyncClient with dependency override applied."""
    # Provides authenticated HTTP client for endpoint testing
    yield ac
```

### Test Files

#### `test_root.py` - Smoke Tests

Basic health checks and authentication validation:

```python
@pytest.mark.anyio
async def test_root_endpoint(client):
    """Test that root endpoint returns success message."""
    resp = await client.get("/")
    assert resp.status_code == 200
```

#### `test_accounts.py` - Account Endpoint Tests

Comprehensive tests for account management:

**Test Categories:**

1. **Authentication Tests** (3 tests)
   - Verify endpoints require authentication
   - Router-level dependency failures return 403

2. **Create Account Tests** (5 tests)
   - Admin/Employee can create for any user
   - Customer can create only for themselves
   - Authorization checks (403 Forbidden)

3. **Read My Accounts Tests** (3 tests)
   - Retrieve user's accounts
   - Handle empty lists
   - Single and multiple accounts

4. **Read Single Account Tests** (5 tests)
   - Owner can view their account
   - Non-owner cannot view (403)
   - Account not found (404)
   - Invalid account ID (422)

5. **Service Method Verification Tests** (3 tests)
   - Ensure services are called with correct parameters
   - Verify dependency injection works

**Example Test:**

```python
@pytest.mark.anyio
async def test_create_account_by_admin_for_any_user(client, mock_account_service):
    """Admin should be able to create account for any user."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    
    account_data = {"accountType": "SAVINGS", "balance": 5000.0, "userId": MOCK_CUSTOMER_2.userId}
    mock_account_service.createAccount.return_value = mock_account_response(
        100, "SAVINGS", MOCK_CUSTOMER_2.userId, 5000.0
    )

    resp = await client.post("/accounts/", json=account_data)
    
    assert resp.status_code == status.HTTP_201_CREATED
    mock_account_service.createAccount.assert_called_once()
```

#### `test_transactions.py` - Transaction Endpoint Tests

Comprehensive tests for fund transfers and account adjustments:

**Test Categories:**

1. **Authentication Tests** (3 tests)
   - All endpoints require authentication

2. **Transfer Funds Tests** (5 tests)
   - Successful transfers
   - Unauthorized source account (403)
   - Insufficient balance (400)
   - Same-account transfers (400)
   - Zero/negative amounts (422 validation)

3. **Account Adjustments Tests (Deposits/Withdrawals)** (4 tests)
   - Successful deposits and withdrawals
   - Unauthorized account access (403)
   - Insufficient balance (400)

4. **Transaction History Tests** (4 tests)
   - Retrieve user's transactions
   - Empty transaction history
   - Custom limit parameter
   - Default limit of 10

5. **Service Method Verification Tests** (2 tests)
   - Verify correct service method calls

**Example Test:**

```python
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
    mock_transaction_service.transfer_funds.return_value = mock_transaction_response(...)

    resp = await client.post("/transactions/transfer", json=transfer_data)
    assert resp.status_code == status.HTTP_200_OK
```

---

## Mocking Strategy

Tests use **unittest.mock** to mock service dependencies:

```python
@pytest.fixture
def mock_account_service():
    """Fixture to mock the AccountService with all required async methods."""
    service = MagicMock(spec=AccountService)
    service.createAccount = AsyncMock()
    service.getAccountsByUserId = AsyncMock()
    service.getAccountByIdAndVerifyOwner = AsyncMock()
    return service
```

**Override Pattern:**

```python
# Override dependencies before the test
app.dependency_overrides[get_account_service] = lambda: mock_account_service
app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)

# Make the request
resp = await client.post("/accounts/", json=data)

# Clear overrides after the test
app.dependency_overrides.clear()
```

---

## Test Data

### Mock Users

Tests use predefined mock users with different roles:

```python
MOCK_ADMIN = User(userId=1, email="admin@test.com", role=UserRole.ADMIN, username="admin_user")
MOCK_EMPLOYEE = User(userId=99, email="emp@test.com", role=UserRole.EMPLOYEE, username="emp_user")
MOCK_CUSTOMER_1 = User(userId=2, email="cust1@test.com", role=UserRole.CUSTOMER, username="cust_one")
MOCK_CUSTOMER_2 = User(userId=3, email="cust2@test.com", role=UserRole.CUSTOMER, username="cust_two")
```

### Mock Response Helpers

Helper functions create properly structured mock responses:

```python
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
```

---

## Running Tests Locally

### Run All Tests with Verbose Output

```bash
pytest -v
```

### Run with Coverage Report

```bash
pytest --cov=app --cov-report=html
# Open htmlcov/index.html to view coverage report
```

### Run Tests in Watch Mode (requires pytest-watch)

```bash
pip install pytest-watch
ptw
```

### Run Tests with Markers

```bash
# Run only fast tests
pytest -m "not slow" -v

# Run tests for a specific endpoint
pytest tests/test_accounts.py -v
```

### Debug a Failing Test

```bash
pytest tests/test_accounts.py::test_create_account_by_admin_for_any_user -vv -s
```

Options:
- `-vv`: Very verbose (shows all assertion details)
- `-s`: Show print statements and stdout

---

## Configuration

### pytest.ini

Located in `backend/pytest.ini`:

```ini
[pytest]
minversion = 7.0
asyncio_mode = auto
anyio_backend = asyncio
testpaths = tests
python_files = test_*.py
addopts = -q --disable-warnings --maxfail=1
```

**Configuration Explanation:**

- `asyncio_mode = auto`: Automatically handle async tests
- `anyio_backend = asyncio`: Use asyncio for async tests (not trio)
- `testpaths = tests`: Only discover tests in the `tests/` directory
- `addopts = -q`: Quiet output by default

---

## Common Patterns

### Testing Authorization (403 Forbidden)

```python
@pytest.mark.anyio
async def test_customer_cannot_create_account_for_another_user(client):
    """Customer should NOT be able to create account for another user."""
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_1)
    
    account_data = {"accountType": "SAVINGS", "balance": 10.0, "userId": MOCK_CUSTOMER_2.userId}

    resp = await client.post("/accounts/", json=account_data)
    
    assert resp.status_code == status.HTTP_403_FORBIDDEN
    assert "Not authorized to create account for this user" in resp.json()["detail"]
```

### Testing Service Method Calls

```python
@pytest.mark.anyio
async def test_service_called_with_correct_params(client, mock_account_service):
    """Verify service method is called with correct parameters."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    
    account_data = {...}
    mock_account_service.createAccount.return_value = {...}

    await client.post("/accounts/", json=account_data)
    
    # Verify the service was called exactly once
    mock_account_service.createAccount.assert_called_once()
```

### Testing Edge Cases

```python
@pytest.mark.anyio
async def test_read_my_accounts_empty(client, mock_account_service):
    """User with no accounts gets empty list."""
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER_2)
    
    mock_account_service.getAccountsByUserId.return_value = []

    resp = await client.get("/accounts/me")
    
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == []
```

---

## CI/CD Integration

### GitHub Actions Workflow

Create `.github/workflows/pytest.yml`:

```yaml
name: Run Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: 3.10
      
      - name: Install dependencies
        run: |
          cd backend
          python -m venv venv
          source venv/bin/activate
          pip install -r requirements.txt
          pip install pytest pytest-asyncio httpx[http2] pytest-cov aiosqlite
      
      - name: Run tests
        run: |
          cd backend
          source venv/bin/activate
          pytest --cov=app --cov-report=xml
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: ./backend/coverage.xml
```

---

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'app'"

**Solution:** Ensure you're running pytest from the `backend/` directory:

```bash
cd backend
pytest tests/
```

### Issue: "RuntimeError: Event loop is closed"

**Solution:** Update `pytest.ini` to use `anyio_backend = asyncio`:

```ini
asyncio_mode = auto
anyio_backend = asyncio
```

### Issue: Tests are slow

**Solution:** Run tests in parallel with `pytest-xdist`:

```bash
pip install pytest-xdist
pytest -n auto  # Use all available CPU cores
```

### Issue: Database locked errors with SQLite

**Solution:** Tests use a temporary sqlite file. Ensure cleanup between test runs:

```bash
rm /tmp/test_db.sqlite
pytest
```

---

## Best Practices

1. **Isolation**: Each test should be independent. Use fixtures to set up state.
2. **Clarity**: Use descriptive test names: `test_create_account_by_admin_for_other_user`
3. **Mocking**: Mock external dependencies (services, DB). Test one thing per test.
4. **Assertions**: Use specific assertions. Avoid broad assertions like `assert response`.
5. **Cleanup**: Always clear dependency overrides after tests: `app.dependency_overrides.clear()`
6. **Coverage**: Aim for >80% code coverage. Use `--cov-report=html` to visualize gaps.

---

## Next Steps

To extend test coverage:

1. **Add Loans Endpoint Tests** (`test_loans.py`)
   - Create, read, eligibility checks
   - Risk scoring logic

2. **Add Users/Auth Endpoint Tests** (`test_users.py`)
   - Login, registration, token refresh
   - Password hashing validation

3. **Add Dashboard Tests** (`test_dashboard.py`)
   - Summary metrics calculation
   - Aggregated data retrieval

4. **Add Integration Tests** (`test_integration.py`)
   - Multi-step workflows (create account → transfer → view history)
   - Real database interactions

---

## Resources

- [pytest Documentation](https://docs.pytest.org/)
- [pytest-asyncio](https://github.com/pytest-dev/pytest-asyncio)
- [httpx Documentation](https://www.python-httpx.org/)
- [FastAPI Testing](https://fastapi.tiangolo.com/advanced/testing-dependencies/)
- [unittest.mock](https://docs.python.org/3/library/unittest.mock.html)
