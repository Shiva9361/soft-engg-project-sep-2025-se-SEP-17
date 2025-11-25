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
async def test_save_cashflow_data():
    """Test saving new cash flow data."""
    repo = CashFlowRepository()
    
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
async def test_find_by_branch():
    """Test finding cash flow data by branch and date range."""
    repo = CashFlowRepository()
    
    today = date.today()
    start_date = today - timedelta(days=30)
    end_date = today
    
    # Should have demo data for BR-001
    data = await repo.findByBranch("BR-001", start_date, end_date)
    
    assert len(data) > 0
    assert all(d.branchId == "BR-001" for d in data)
    assert all(start_date <= d.date <= end_date for d in data)


@pytest.mark.asyncio
async def test_find_by_branch_specific_date_range():
    """Test finding data within specific date range."""
    repo = CashFlowRepository()
    
    today = date.today()
    # Get last 7 days only
    start_date = today - timedelta(days=7)
    end_date = today
    
    data = await repo.findByBranch("BR-001", start_date, end_date)
    
    # Should have data for last 7 days
    assert len(data) > 0
    assert all(d.date >= start_date for d in data)
    assert all(d.date <= end_date for d in data)


@pytest.mark.asyncio
async def test_find_by_branch_no_data():
    """Test finding data for branch with no records."""
    repo = CashFlowRepository()
    
    today = date.today()
    data = await repo.findByBranch("NONEXISTENT-BRANCH", today - timedelta(days=30), today)
    
    assert len(data) == 0


@pytest.mark.asyncio
async def test_find_by_branch_narrow_date_range():
    """Test with very narrow date range."""
    repo = CashFlowRepository()
    
    # Single day
    today = date.today()
    data = await repo.findByBranch("BR-001", today, today)
    
    # Should only have today's data (if it exists)
    assert all(d.date == today for d in data)


@pytest.mark.asyncio
async def test_demo_data_loaded():
    """Test that demo data is loaded for multiple branches."""
    repo = CashFlowRepository()
    
    today = date.today()
    start_date = today - timedelta(days=60)
    
    # Check all demo branches have data
    for branch_id in ["BR-001", "BR-002", "BR-003"]:
        data = await repo.findByBranch(branch_id, start_date, today)
        assert len(data) > 0


@pytest.mark.asyncio
async def test_cashflow_data_structure():
    """Test that cash flow data has all required fields."""
    repo = CashFlowRepository()
    
    today = date.today()
    start_date = today - timedelta(days=7)
    
    data_list = await repo.findByBranch("BR-001", start_date, today)
    
    for data in data_list:
        assert data.dataId is not None
        assert data.branchId == "BR-001"
        assert isinstance(data.date, date)
        assert isinstance(data.cashInflow, (int, float))
        assert isinstance(data.cashOutflow, (int, float))
        assert isinstance(data.closingBalance, (int, float))


@pytest.mark.asyncio
async def test_save_multiple_entries():
    """Test saving multiple cash flow entries."""
    repo = CashFlowRepository()
    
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
async def test_closing_balance_progression():
    """Test that demo data shows realistic balance progression."""
    repo = CashFlowRepository()
    
    today = date.today()
    start_date = today - timedelta(days=30)
    
    data = await repo.findByBranch("BR-001", start_date, today)
    
    # Sort by date
    data_sorted = sorted(data, key=lambda x: x.date)
    
    # Verify each day's calculation makes sense
    for i in range(1, len(data_sorted)):
        prev = data_sorted[i - 1]
        curr = data_sorted[i]
        
        # Current closing should be previous closing + inflow - outflow (approximately)
        expected_balance = prev.closingBalance + curr.cashInflow - curr.cashOutflow
        # Allow some variance due to rounding
        assert abs(curr.closingBalance - expected_balance) < 1.0
