"""
Tests for database and dependency injection functions.
"""
import pytest
from unittest.mock import Mock, AsyncMock
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db, Base, engine, AsyncSessionLocal
from app.dependencies import (
    get_user_repo,
    get_auth_service,
    get_account_repo,
    get_transaction_repo,
    get_loan_repo
)
from app.repository.user_repository import UserRepository
from app.repository.account_repository import AccountRepository
from app.repository.transaction_repository import TransactionRepository
from app.repository.loan_repository import LoanRepository
from app.services.auth_service import AuthenticationService


# Database Tests

def test_engine_is_created():
    """Test that database engine is created."""
    assert engine is not None
    assert str(engine.url).startswith("postgresql+asyncpg://")


def test_base_declarative_exists():
    """Test that Base declarative is available."""
    assert Base is not None


def test_session_local_configured():
    """Test that AsyncSessionLocal is configured correctly."""
    assert AsyncSessionLocal is not None
    # Check that expire_on_commit is False
    assert AsyncSessionLocal.kw.get("expire_on_commit") is False
    assert AsyncSessionLocal.kw.get("autocommit") is False
    assert AsyncSessionLocal.kw.get("autoflush") is False


@pytest.mark.asyncio
async def test_get_db_yields_session():
    """Test that get_db yields an AsyncSession."""
    async for session in get_db():
        assert isinstance(session, AsyncSession)
        # Only test one iteration
        break


# Dependency Injection Tests

@pytest.mark.asyncio
async def test_get_user_repo():
    """Test that get_user_repo returns UserRepository instance."""
    mock_db = Mock(spec=AsyncSession)
    
    repo = get_user_repo(db=mock_db)
    
    assert isinstance(repo, UserRepository)
    assert repo.db is mock_db


@pytest.mark.asyncio
async def test_get_account_repo():
    """Test that get_account_repo returns AccountRepository instance."""
    mock_db = Mock(spec=AsyncSession)
    
    repo = get_account_repo(db=mock_db)
    
    assert isinstance(repo, AccountRepository)
    assert repo.db is mock_db


@pytest.mark.asyncio
async def test_get_transaction_repo():
    """Test that get_transaction_repo returns TransactionRepository instance."""
    mock_db = Mock(spec=AsyncSession)
    
    repo = get_transaction_repo(db=mock_db)
    
    assert isinstance(repo, TransactionRepository)
    assert repo.db is mock_db


@pytest.mark.asyncio
async def test_get_loan_repo():
    """Test that get_loan_repo returns LoanRepository instance."""
    mock_db = Mock(spec=AsyncSession)
    
    repo = get_loan_repo(db=mock_db)
    
    assert isinstance(repo, LoanRepository)
    assert repo.db is mock_db


@pytest.mark.asyncio
async def test_get_auth_service():
    """Test that get_auth_service returns AuthenticationService instance."""
    mock_db = Mock(spec=AsyncSession)
    user_repo = get_user_repo(db=mock_db)
    
    auth_service = get_auth_service(user_repo=user_repo)
    
    assert isinstance(auth_service, AuthenticationService)


def test_repository_dependency_injection_pattern():
    """Test that repository dependencies follow correct pattern."""
    mock_db = Mock(spec=AsyncSession)
    
    # All repo getters should accept db session and return appropriate repo
    user_repo = get_user_repo(db=mock_db)
    account_repo = get_account_repo(db=mock_db)
    transaction_repo = get_transaction_repo(db=mock_db)
    loan_repo = get_loan_repo(db=mock_db)
    
    # All should have db attribute
    assert user_repo.db is mock_db
    assert account_repo.db is mock_db
    assert transaction_repo.db is mock_db
    assert loan_repo.db is mock_db
