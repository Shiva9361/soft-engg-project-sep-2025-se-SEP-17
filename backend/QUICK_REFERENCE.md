# Quick Reference: Pytest for Banking Application

## Installation (One-time)

```bash
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows PowerShell
source .venv/bin/activate           # Linux/Mac

pip install -r requirements.txt
pip install -r requirements-dev.txt
```

## Common Commands

### Run All Tests
```bash
pytest
pytest -v              # Verbose output
pytest -q              # Quiet output
```

### Run Specific Tests
```bash
pytest tests/test_accounts.py                                    # Single file
pytest tests/test_accounts.py::test_create_account_by_admin_*   # Pattern match
pytest -k "admin"                                               # By test name
```

### With Coverage
```bash
pytest --cov=app                              # Basic coverage
pytest --cov=app --cov-report=term-missing   # Show missing lines
pytest --cov=app --cov-report=html           # HTML report (view htmlcov/index.html)
```

### Debug Mode
```bash
pytest -v -s tests/test_accounts.py::test_name          # Show prints
pytest -vv tests/test_accounts.py::test_name            # Very verbose
pytest --pdb                                            # Drop to debugger on failure
pytest --trace                                          # Trace mode
```

### Performance
```bash
pytest --durations=10                     # Show slowest 10 tests
pip install pytest-xdist
pytest -n auto                            # Run in parallel (all CPU cores)
```

## Test Files

| File | Tests | Focus |
|------|-------|-------|
| `test_root.py` | 4 | Health checks, root endpoint |
| `test_accounts.py` | 38 | Account CRUD, authorization |
| `test_transactions.py` | 36 | Transfers, deposits, history |

## Key Concepts

### Mock Users
```python
MOCK_ADMIN = User(userId=1, role=UserRole.ADMIN, ...)
MOCK_EMPLOYEE = User(userId=99, role=UserRole.EMPLOYEE, ...)
MOCK_CUSTOMER_1 = User(userId=2, role=UserRole.CUSTOMER, ...)
```

### Test Pattern
```python
@pytest.mark.anyio
async def test_something(client, mock_account_service):
    # 1. Setup overrides
    app.dependency_overrides[get_account_service] = lambda: mock_account_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    
    # 2. Configure mocks
    mock_account_service.createAccount.return_value = {...}
    
    # 3. Make request
    resp = await client.post("/accounts/", json=data)
    
    # 4. Assert results
    assert resp.status_code == 201
    mock_account_service.createAccount.assert_called_once()
    
    # 5. Cleanup
    app.dependency_overrides.clear()
```

## Status Codes

| Code | Meaning | Common Cause |
|------|---------|--------------|
| 200 | OK | Success |
| 201 | Created | Resource created |
| 400 | Bad Request | Invalid data, insufficient balance |
| 403 | Forbidden | Authorization failed |
| 404 | Not Found | Resource not found |
| 422 | Unprocessable | Validation error (FastAPI) |

## Files to Review

- `backend/TESTING.md` - Full testing guide with examples
- `backend/pytest.ini` - Test configuration
- `backend/tests/conftest.py` - Fixtures and setup
- `backend/requirements-dev.txt` - All dev dependencies
- `.github/workflows/pytest.yml` - CI/CD configuration

## Summary

✅ **78 passing tests**  
✅ **100% accounts endpoint covered**  
✅ **100% transactions endpoint covered**  
✅ **Ready for CI/CD**  
✅ **Documentation complete**  

Run `pytest` in the `backend/` directory to execute all tests.
