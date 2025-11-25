"""
Test suite for the Financial Advisory API endpoints.
Tests cover:
- Personalized financial tips
- Spending analysis
- Saving suggestions
- Investment recommendations
- Authentication requirements
"""

import pytest
from datetime import datetime, date, timedelta
from unittest.mock import AsyncMock, MagicMock
from fastapi import status
from decimal import Decimal

from app.main import app
from app.endpoints.financial_advisory import get_financial_service
from app.endpoints.users import get_current_user
from app.models.user_model import User
from app.enums.user_enum import UserRole
from app.services.financial_service import FinancialAdvisoryService


# ---------------------------------------------------------------------------
# Helpers & Fixtures
# ---------------------------------------------------------------------------

def mock_personalized_tips():
    return {
        "tips": [
            {
                "tipId": "TIP-1",
                "userId": 1,
                "category": "SAVING",
                "title": "Automatic Savings",
                "content": "Consider setting up automatic savings transfers",
                "priority": 1,
                "generatedAt": datetime.now(),
                "isRead": False
            },
            {
                "tipId": "TIP-2",
                "userId": 1,
                "category": "EXPENSE_MANAGEMENT",
                "title": "Dining Expenses",
                "content": "Reduce dining out expenses by 20%",
                "priority": 2,
                "generatedAt": datetime.now(),
                "isRead": False
            },
            {
                "tipId": "TIP-3",
                "userId": 1,
                "category": "INVESTMENT",
                "title": "Portfolio Diversification",
                "content": "Diversify your portfolio with index funds",
                "priority": 3,
                "generatedAt": datetime.now(),
                "isRead": False
            }
        ],
        "total": 3
    }


def mock_spending_analysis():
    return {
        "totalSpent": Decimal("15000.00"),
        "categoryBreakdown": {
            "Food": Decimal("3000.00"),
            "Transport": Decimal("2000.00"),
            "Shopping": Decimal("5000.00"),
            "Bills": Decimal("5000.00")
        },
        "trends": [
            "Your shopping expenses increased by 30% this month"
        ],
        "anomalies": [
            "Consider reducing discretionary spending"
        ]
    }


def mock_saving_suggestions():
    return {
        "suggestions": [
            "Set up a recurring deposit",
            "Use savings account with higher interest rate",
            "Consider fixed deposits for better returns"
        ]
    }


def mock_investment_recommendations(risk_profile: str = "moderate"):
    recommendations_map = {
        "conservative": [
            "Fixed Deposits - Low risk, stable returns",
            "Government Bonds - Secure investment option",
            "Savings Account - Liquid and accessible"
        ],
        "moderate": [
            "Index Funds - Diversified market exposure",
            "Fixed Deposits - Stable component",
            "Bonds - Balanced risk-return",
            "Stocks - Growth potential"
        ],
        "aggressive": [
            "Stocks - High growth potential",
            "Mutual Funds - Professional management",
            "Index Funds - Market performance"
        ]
    }
    
    return {
        "recommendations": recommendations_map.get(risk_profile, recommendations_map["moderate"])
    }


@pytest.fixture
def mock_financial_service():
    svc = MagicMock(spec=FinancialAdvisoryService)
    svc.generatePersonalizedTips = AsyncMock()
    svc.analyzeSpendingPattern = AsyncMock()
    svc.getSavingSuggestions = AsyncMock()
    svc.getInvestmentRecommendations = AsyncMock()
    return svc


# Mock users
MOCK_CUSTOMER = User(userId=1, email="customer@test.com", role=UserRole.CUSTOMER, username="customer_user", createdAt=datetime.now())
MOCK_ADMIN = User(userId=2, email="admin@test.com", role=UserRole.ADMIN, username="admin_user", createdAt=datetime.now())


def override_get_current_user(user: User):
    async def _override():
        return user
    return _override


# ---------------------------------------------------------------------------
# Authentication Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_tips_requires_authentication(client):
    """Test that tips endpoint requires authentication."""
    resp = await client.get("/financial-advisory/tips")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_analyze_spending_requires_authentication(client):
    """Test that spending analysis endpoint requires authentication."""
    resp = await client.post("/financial-advisory/spending-analysis", json={
        "startDate": "2025-11-01",
        "endDate": "2025-11-25"
    })
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_get_savings_requires_authentication(client):
    """Test that savings endpoint requires authentication."""
    resp = await client.get("/financial-advisory/savings")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.anyio
async def test_get_investments_requires_authentication(client):
    """Test that investments endpoint requires authentication."""
    resp = await client.get("/financial-advisory/investment-recommendations")
    assert resp.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# Personalized Tips Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_personalized_tips_success(client, mock_financial_service):
    """Test successful retrieval of personalized tips."""
    app.dependency_overrides[get_financial_service] = lambda: mock_financial_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_financial_service.generatePersonalizedTips.return_value = mock_personalized_tips()
    
    resp = await client.get("/financial-advisory/tips")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert "tips" in data
    assert len(data["tips"]) == 3
    assert data["total"] == 3
    mock_financial_service.generatePersonalizedTips.assert_called_once_with(1)
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_tips_for_different_users(client, mock_financial_service):
    """Test tips are personalized for different users."""
    app.dependency_overrides[get_financial_service] = lambda: mock_financial_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_ADMIN)
    
    mock_financial_service.generatePersonalizedTips.return_value = mock_personalized_tips()
    
    resp = await client.get("/financial-advisory/tips")
    
    assert resp.status_code == status.HTTP_200_OK
    mock_financial_service.generatePersonalizedTips.assert_called_once_with(2)
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Spending Analysis Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_analyze_spending_success(client, mock_financial_service):
    """Test successful spending pattern analysis."""
    app.dependency_overrides[get_financial_service] = lambda: mock_financial_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_financial_service.analyzeSpendingPattern.return_value = mock_spending_analysis()
    
    resp = await client.post("/financial-advisory/spending-analysis", json={
        "startDate": "2025-11-01",
        "endDate": "2025-11-25"
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert float(data["totalSpent"]) == 15000.00
    assert "categoryBreakdown" in data
    assert "trends" in data
    assert len(data["trends"]) >= 1
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_spending_analysis_date_range(client, mock_financial_service):
    """Test spending analysis with custom date range."""
    app.dependency_overrides[get_financial_service] = lambda: mock_financial_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_financial_service.analyzeSpendingPattern.return_value = mock_spending_analysis()
    
    start = date(2025, 10, 1)
    end = date(2025, 10, 31)
    resp = await client.post("/financial-advisory/spending-analysis", json={
        "startDate": start.isoformat(),
        "endDate": end.isoformat()
    })
    
    assert resp.status_code == status.HTTP_200_OK
    # Verify service was called with datetime objects
    call_args = mock_financial_service.analyzeSpendingPattern.call_args[0]
    assert call_args[0] == 1  # user_id
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_spending_analysis_category_breakdown(client, mock_financial_service):
    """Test spending analysis includes category breakdown."""
    app.dependency_overrides[get_financial_service] = lambda: mock_financial_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_financial_service.analyzeSpendingPattern.return_value = mock_spending_analysis()
    
    resp = await client.post("/financial-advisory/spending-analysis", json={
        "startDate": "2025-11-01",
        "endDate": "2025-11-25"
    })
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert "Food" in data["categoryBreakdown"]
    assert "Transport" in data["categoryBreakdown"]
    assert float(data["categoryBreakdown"]["Shopping"]) == 5000.00
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Saving Suggestions Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_saving_suggestions_success(client, mock_financial_service):
    """Test successful retrieval of saving suggestions."""
    app.dependency_overrides[get_financial_service] = lambda: mock_financial_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_financial_service.getSavingSuggestions.return_value = mock_saving_suggestions()
    
    resp = await client.get("/financial-advisory/savings")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data["suggestions"]) >= 1
    mock_financial_service.getSavingSuggestions.assert_called_once_with(1)
    
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Investment Recommendations Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_get_investment_recommendations_default(client, mock_financial_service):
    """Test investment recommendations with default risk profile."""
    app.dependency_overrides[get_financial_service] = lambda: mock_financial_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_financial_service.getInvestmentRecommendations.return_value = mock_investment_recommendations("moderate")
    
    resp = await client.get("/financial-advisory/investment-recommendations")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data["recommendations"]) >= 1
    mock_financial_service.getInvestmentRecommendations.assert_called_once_with(1, "moderate")
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_investment_recommendations_conservative(client, mock_financial_service):
    """Test conservative investment recommendations."""
    app.dependency_overrides[get_financial_service] = lambda: mock_financial_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_financial_service.getInvestmentRecommendations.return_value = mock_investment_recommendations("conservative")
    
    resp = await client.get("/financial-advisory/investment-recommendations?riskProfile=conservative")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data["recommendations"]) >= 1
    mock_financial_service.getInvestmentRecommendations.assert_called_once_with(1, "conservative")
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_investment_recommendations_aggressive(client, mock_financial_service):
    """Test aggressive investment recommendations."""
    app.dependency_overrides[get_financial_service] = lambda: mock_financial_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_financial_service.getInvestmentRecommendations.return_value = mock_investment_recommendations("aggressive")
    
    resp = await client.get("/financial-advisory/investment-recommendations?riskProfile=aggressive")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert len(data["recommendations"]) >= 1
    
    app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_investment_recommendations_list(client, mock_financial_service):
    """Test investment recommendations are returned as list of strings."""
    app.dependency_overrides[get_financial_service] = lambda: mock_financial_service
    app.dependency_overrides[get_current_user] = override_get_current_user(MOCK_CUSTOMER)
    
    mock_financial_service.getInvestmentRecommendations.return_value = mock_investment_recommendations("moderate")
    
    resp = await client.get("/financial-advisory/investment-recommendations?riskProfile=moderate")
    
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    
    # Verify recommendations are strings
    for rec in data["recommendations"]:
        assert isinstance(rec, str)
    
    app.dependency_overrides.clear()
