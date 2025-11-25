"""
Unit tests for FinancialRepository (in-memory).
Tests in-memory operations for transaction and financial tip management.
"""

import pytest
from datetime import datetime, timedelta
from decimal import Decimal

from app.repository.financial_repository import TransactionRepository, FinancialTipRepository
from app.schemas.financial_schema import Transaction, FinancialTip
from app.enums.financial_enum import TransactionType, TipCategory


# ---------------------------------------------------------------------------
# Transaction Repository Tests
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_find_transactions_by_user_id():
    """Test finding transactions by user ID and date range."""
    repo = TransactionRepository()
    
    now = datetime.utcnow()
    start = now - timedelta(days=30)
    end = now
    
    # Demo data has user 1 transactions
    transactions = await repo.findByUserId(1, start, end)
    
    assert len(transactions) > 0
    assert all(tx.userId == 1 for tx in transactions)
    assert all(start <= tx.timestamp <= end for tx in transactions)


@pytest.mark.asyncio
async def test_find_transactions_narrow_date_range():
    """Test with narrow date range."""
    repo = TransactionRepository()
    
    now = datetime.utcnow()
    # Last 3 days only
    start = now - timedelta(days=3)
    end = now
    
    transactions = await repo.findByUserId(1, start, end)
    
    # Should have fewer results than full range
    assert all(tx.timestamp >= start for tx in transactions)
    assert all(tx.timestamp <= end for tx in transactions)


@pytest.mark.asyncio
async def test_find_transactions_no_results():
    """Test finding transactions for user with no data."""
    repo = TransactionRepository()
    
    now = datetime.utcnow()
    # User that doesn't exist in demo data
    transactions = await repo.findByUserId(999, now - timedelta(days=30), now)
    
    assert len(transactions) == 0


@pytest.mark.asyncio
async def test_transaction_types_in_demo_data():
    """Test that demo data includes different transaction types."""
    repo = TransactionRepository()
    
    now = datetime.utcnow()
    transactions = await repo.findByUserId(1, now - timedelta(days=30), now)
    
    types = {tx.type for tx in transactions}
    
    # Should have variety of types
    assert len(types) > 1
    # Check specific types exist
    assert any(t in types for t in [TransactionType.CREDIT, TransactionType.DEBIT, TransactionType.TRANSFER])


@pytest.mark.asyncio
async def test_transaction_data_structure():
    """Test transaction objects have all required fields."""
    repo = TransactionRepository()
    
    now = datetime.utcnow()
    transactions = await repo.findByUserId(1, now - timedelta(days=30), now)
    
    for tx in transactions:
        assert tx.transactionId is not None
        assert tx.userId is not None
        assert tx.accountId is not None
        assert isinstance(tx.amount, Decimal)
        assert tx.type in [TransactionType.CREDIT, TransactionType.DEBIT, TransactionType.TRANSFER]
        assert tx.category is not None
        assert tx.timestamp is not None
        assert tx.description is not None


@pytest.mark.asyncio
async def test_demo_data_loaded():
    """Test that demo data is properly loaded."""
    repo = TransactionRepository()
    
    # Check that demo data exists
    assert len(repo._storage) > 0
    
    # Verify sample categories
    categories = {tx.category for tx in repo._storage}
    assert "Groceries" in categories or "Salary" in categories


# ---------------------------------------------------------------------------
# FinancialTip Repository Tests
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_find_tips_by_user_id():
    """Test finding financial tips by user ID."""
    repo = FinancialTipRepository()
    
    # Demo data should have tips for user 1
    tips = await repo.findByUserId(1)
    
    assert len(tips) > 0
    assert all(tip.userId == 1 for tip in tips)


@pytest.mark.asyncio
async def test_find_tips_no_results():
    """Test finding tips for user with no tips."""
    repo = FinancialTipRepository()
    
    tips = await repo.findByUserId(999)
    
    assert len(tips) == 0


@pytest.mark.asyncio
async def test_save_financial_tip():
    """Test saving a new financial tip."""
    repo = FinancialTipRepository()
    
    tip = FinancialTip(
        tipId="TIP-NEW",
        userId=100,
        category=TipCategory.SAVING,
        title="Test Tip",
        content="This is a test tip",
        priority=1,
        generatedAt=datetime.utcnow(),
        isRead=False
    )
    
    saved_tip = await repo.save(tip)
    
    assert saved_tip.tipId == "TIP-NEW"
    assert saved_tip.userId == 100
    
    # Verify it's retrievable
    tips = await repo.findByUserId(100)
    assert len(tips) == 1
    assert tips[0].tipId == "TIP-NEW"


@pytest.mark.asyncio
async def test_tip_categories_in_demo_data():
    """Test that demo data includes different tip categories."""
    repo = FinancialTipRepository()
    
    tips = await repo.findByUserId(1)
    
    categories = {tip.category for tip in tips}
    
    # Should have variety of categories
    assert len(categories) > 1


@pytest.mark.asyncio
async def test_tip_data_structure():
    """Test tip objects have all required fields."""
    repo = FinancialTipRepository()
    
    tips = await repo.findByUserId(1)
    
    for tip in tips:
        assert tip.tipId is not None
        assert tip.userId is not None
        assert tip.category in [
            TipCategory.SAVING,
            TipCategory.INVESTMENT,
            TipCategory.EXPENSE_MANAGEMENT,
            TipCategory.DEBT_REDUCTION,
            TipCategory.TAX_PLANNING
        ]
        assert tip.title is not None
        assert tip.content is not None
        assert isinstance(tip.priority, int)
        assert tip.generatedAt is not None
        assert isinstance(tip.isRead, bool)


@pytest.mark.asyncio
async def test_tip_priority_values():
    """Test that tips have valid priority values."""
    repo = FinancialTipRepository()
    
    tips = await repo.findByUserId(1)
    
    # Priorities should be reasonable (1-5 typically)
    for tip in tips:
        assert 1 <= tip.priority <= 5


@pytest.mark.asyncio
async def test_save_multiple_tips():
    """Test saving multiple tips for same user."""
    repo = FinancialTipRepository()
    
    tips = [
        FinancialTip(
            tipId=f"TIP-MULTI-{i}",
            userId=200,
            category=TipCategory.SAVING,
            title=f"Tip {i}",
            content=f"Content {i}",
            priority=i,
            generatedAt=datetime.utcnow(),
            isRead=False
        )
        for i in range(3)
    ]
    
    for tip in tips:
        await repo.save(tip)
    
    saved_tips = await repo.findByUserId(200)
    assert len(saved_tips) == 3


@pytest.mark.asyncio
async def test_demo_data_tip_content():
    """Test that demo tips have meaningful content."""
    repo = FinancialTipRepository()
    
    tips = await repo.findByUserId(1)
    
    # Check that tips have substantial content
    for tip in tips:
        assert len(tip.title) > 0
        assert len(tip.content) > 10  # Should have meaningful content
