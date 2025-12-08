"""
Unit tests for CashFlowRepository (in-memory).
Tests in-memory operations for cash flow data management.
"""

import pytest
from datetime import date, timedelta
import uuid

from app.repository.cashflow_repository import CashFlowRepository
from app.schemas.cashflow_schema import CashFlowData


# ---------------------------------------------------------------------------
# CashFlow Repository Tests
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_save_cashflow_data(db_session):
    """Test saving new cash flow data."""
    repo = CashFlowRepository(db_session)
    
    data = CashFlowData(
        dataId=str(uuid.uuid4()),
        branchId="BR-TEST",
        date=date.today(),
        cashInflow=10000.00,
        cashOutflow=5000.00,
        closingBalance=5000.00
    )
    
    saved_data = await repo.save(data)
    
    assert saved_data.dataId == data.dataId
    assert saved_data.branchId == "BR-TEST"
    assert saved_data.cashInflow == 10000.00


@pytest.mark.asyncio
async def test_find_by_branch(db_session):
    """Test finding cash flow data by branch and date range."""
    repo = CashFlowRepository(db_session)
    
    today = date.today()
    start_date = today - timedelta(days=30)
    end_date = today
    
    # Create test data for BR-001
    for i in range(10):
        data = CashFlowData(
            dataId=str(uuid.uuid4()),
            branchId="BR-001",
            date=today - timedelta(days=i),
            cashInflow=1000.00 * (i + 1),
            cashOutflow=500.00 * (i + 1),
            closingBalance=500.00 * (i + 1)
        )
        await repo.save(data)
    
    data = await repo.findByBranch("BR-001", start_date, end_date)
    
    assert len(data) > 0
    assert all(d.branchId == "BR-001" for d in data)
    assert all(start_date <= d.date <= end_date for d in data)


@pytest.mark.asyncio
async def test_find_by_branch_specific_date_range(db_session):
    """Test finding data within specific date range."""
    repo = CashFlowRepository(db_session)
    
    today = date.today()
    # Get last 7 days only
    start_date = today - timedelta(days=7)
    end_date = today
    
    # Create test data for last 10 days
    for i in range(10):
        data = CashFlowData(
            dataId=str(uuid.uuid4()),
            branchId="BR-001",
            date=today - timedelta(days=i),
            cashInflow=1000.00,
            cashOutflow=500.00,
            closingBalance=500.00
        )
        await repo.save(data)
    
    data = await repo.findByBranch("BR-001", start_date, end_date)
    
    # Should have data for last 7 days (8 days total including start and end)
    assert len(data) > 0
    assert all(d.date >= start_date for d in data)
    assert all(d.date <= end_date for d in data)


@pytest.mark.asyncio
async def test_find_by_branch_no_data(db_session):
    """Test finding data for branch with no records."""
    repo = CashFlowRepository(db_session)
    
    today = date.today()
    data = await repo.findByBranch("NONEXISTENT-BRANCH", today - timedelta(days=30), today)
    
    assert len(data) == 0


@pytest.mark.asyncio
async def test_find_by_branch_narrow_date_range(db_session):
    """Test with very narrow date range."""
    repo = CashFlowRepository(db_session)
    
    # Single day
    today = date.today()
    
    # Create test data for today
    data = CashFlowData(
        dataId=str(uuid.uuid4()),
        branchId="BR-001",
        date=today,
        cashInflow=1000.00,
        cashOutflow=500.00,
        closingBalance=500.00
    )
    await repo.save(data)
    
    data_list = await repo.findByBranch("BR-001", today, today)
    
    # Should only have today's data
    assert len(data_list) > 0
    assert all(d.date == today for d in data_list)


@pytest.mark.asyncio
async def test_demo_data_loaded(db_session):
    """Test that data can be saved for multiple branches."""
    repo = CashFlowRepository(db_session)
    
    today = date.today()
    start_date = today - timedelta(days=60)
    
    # Create test data for multiple branches
    for branch_id in ["BR-001", "BR-002", "BR-003"]:
        for i in range(5):
            data = CashFlowData(
                dataId=str(uuid.uuid4()),
                branchId=branch_id,
                date=today - timedelta(days=i),
                cashInflow=1000.00,
                cashOutflow=500.00,
                closingBalance=500.00
            )
            await repo.save(data)
    
    # Check all branches have data
    for branch_id in ["BR-001", "BR-002", "BR-003"]:
        data = await repo.findByBranch(branch_id, start_date, today)
        assert len(data) > 0


@pytest.mark.asyncio
async def test_cashflow_data_structure(db_session):
    """Test that cash flow data has all required fields."""
    repo = CashFlowRepository(db_session)
    
    today = date.today()
    start_date = today - timedelta(days=7)
    
    # Create test data
    for i in range(5):
        data = CashFlowData(
            dataId=str(uuid.uuid4()),
            branchId="BR-001",
            date=today - timedelta(days=i),
            cashInflow=1000.00,
            cashOutflow=500.00,
            closingBalance=500.00
        )
        await repo.save(data)
    
    data_list = await repo.findByBranch("BR-001", start_date, today)
    
    for data in data_list:
        assert data.dataId is not None
        assert data.branchId == "BR-001"
        assert isinstance(data.date, date)
        assert isinstance(data.cashInflow, (int, float))
        assert isinstance(data.cashOutflow, (int, float))
        assert isinstance(data.closingBalance, (int, float))


@pytest.mark.asyncio
async def test_save_multiple_entries(db_session):
    """Test saving multiple cash flow entries."""
    repo = CashFlowRepository(db_session)
    
    entries = [
        CashFlowData(
            dataId=str(uuid.uuid4()),
            branchId="BR-MULTI",
            date=date.today() - timedelta(days=i),
            cashInflow=float(1000 * i),
            cashOutflow=float(500 * i),
            closingBalance=float(500 * i)
        )
        for i in range(5)
    ]
    
    for entry in entries:
        await repo.save(entry)
    
    # Verify all saved
    retrieved = await repo.findByBranch(
        "BR-MULTI",
        date.today() - timedelta(days=10),
        date.today()
    )
    
    assert len(retrieved) >= 5


@pytest.mark.asyncio
async def test_closing_balance_progression(db_session):
    """Test that balance progression is calculated correctly."""
    repo = CashFlowRepository(db_session)
    
    today = date.today()
    start_date = today - timedelta(days=30)
    
    # Create test data with proper balance progression
    closing_balance = 10000.00
    for i in range(10, 0, -1):  # Create in reverse order
        cash_inflow = 1000.00
        cash_outflow = 500.00
        
        data = CashFlowData(
            dataId=str(uuid.uuid4()),
            branchId="BR-001",
            date=today - timedelta(days=i),
            cashInflow=cash_inflow,
            cashOutflow=cash_outflow,
            closingBalance=closing_balance
        )
        await repo.save(data)
        
        # Update closing balance for next day
        closing_balance = closing_balance + cash_inflow - cash_outflow
    
    data = await repo.findByBranch("BR-001", start_date, today)
    
    # Sort by date
    data_sorted = sorted(data, key=lambda x: x.date)
    
    # Verify each day's calculation makes sense
    for i in range(1, len(data_sorted)):
        prev = data_sorted[i - 1]
        curr = data_sorted[i]
        
        # Current closing should be previous closing + inflow - outflow
        expected_balance = prev.closingBalance + curr.cashInflow - curr.cashOutflow
        # Allow some variance due to rounding
        assert abs(curr.closingBalance - expected_balance) < 1.0
