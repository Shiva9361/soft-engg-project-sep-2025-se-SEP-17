"""
Unit tests for LoanRepository.
Tests database operations for loan application management.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal
from datetime import datetime

from app.repository.loan_repository import LoanRepository
from app.models.loan_model import LoanApplication
from app.models.user_model import User
from app.enums.loan_enum import LoanType, LoanStatus
from app.enums.user_enum import UserRole


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
async def loan_repo(db_session: AsyncSession):
    return LoanRepository(db_session)


@pytest.fixture
async def sample_user(db_session: AsyncSession):
    user = User(
        username="loanuser",
        email="loanuser@example.com",
        passwordHash="hashed_pass",
        role=UserRole.CUSTOMER
    )
    db_session.add(user)
    await db_session.flush()
    await db_session.refresh(user)
    return user


@pytest.fixture
async def sample_loan(db_session: AsyncSession, sample_user: User):
    loan = LoanApplication(
        userId=sample_user.userId,
        loanType=LoanType.PERSONAL,
        requestedAmount=Decimal("50000.00"),
        tenure=36,
        purpose="Home renovation",
        status=LoanStatus.SUBMITTED
    )
    db_session.add(loan)
    await db_session.flush()
    await db_session.refresh(loan)
    return loan


# ---------------------------------------------------------------------------
# Loan Repository Tests
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_save_application(loan_repo, sample_user):
    """Test saving a new loan application."""
    loan = LoanApplication(
        userId=sample_user.userId,
        loanType=LoanType.HOME,
        requestedAmount=Decimal("200000.00"),
        tenure=240,
        purpose="Purchase new home",
        status=LoanStatus.DRAFT
    )
    
    saved_loan = await loan_repo.saveApplication(loan)
    
    assert saved_loan.applicationId is not None
    assert saved_loan.loanType == LoanType.HOME
    assert saved_loan.requestedAmount == Decimal("200000.00")
    assert saved_loan.tenure == 240
    assert saved_loan.purpose == "Purchase new home"


@pytest.mark.asyncio
async def test_find_by_id(loan_repo, sample_loan):
    """Test finding loan application by ID."""
    found_loan = await loan_repo.findById(sample_loan.applicationId)
    
    assert found_loan is not None
    assert found_loan.applicationId == sample_loan.applicationId
    assert found_loan.loanType == LoanType.PERSONAL


@pytest.mark.asyncio
async def test_find_by_id_not_found(loan_repo):
    """Test finding non-existent loan application."""
    found_loan = await loan_repo.findById(99999)
    
    assert found_loan is None


@pytest.mark.asyncio
async def test_find_by_user_id(loan_repo, sample_user, db_session):
    """Test finding all loan applications for a user."""
    # Create multiple loans
    loans = [
        LoanApplication(
            userId=sample_user.userId,
            loanType=LoanType.PERSONAL,
            requestedAmount=Decimal("10000.00"),
            tenure=12,
            purpose="Emergency"
        ),
        LoanApplication(
            userId=sample_user.userId,
            loanType=LoanType.VEHICLE,
            requestedAmount=Decimal("25000.00"),
            tenure=60,
            purpose="Buy car"
        )
    ]
    
    for loan in loans:
        db_session.add(loan)
    await db_session.flush()
    
    user_loans = await loan_repo.findByUserId(sample_user.userId)
    
    assert len(user_loans) >= 2


@pytest.mark.asyncio
async def test_find_by_user_id_ordered(loan_repo, sample_user, db_session):
    """Test that loans are ordered by appliedAt descending."""
    from datetime import datetime, timedelta
    
    # Create loans at different times
    past_time = datetime.utcnow() - timedelta(hours=2)
    recent_time = datetime.utcnow() - timedelta(hours=1)
    
    loan1 = LoanApplication(
        userId=sample_user.userId,
        loanType=LoanType.PERSONAL,
        requestedAmount=Decimal("5000.00"),
        tenure=12,
        purpose="First loan",
        appliedAt=past_time
    )
    db_session.add(loan1)
    await db_session.flush()
    
    loan2 = LoanApplication(
        userId=sample_user.userId,
        loanType=LoanType.EDUCATION,
        requestedAmount=Decimal("15000.00"),
        tenure=24,
        purpose="Second loan",
        appliedAt=recent_time
    )
    db_session.add(loan2)
    await db_session.flush()
    
    user_loans = await loan_repo.findByUserId(sample_user.userId)
    
    # Should have at least 2 loans
    assert len(user_loans) >= 2
    # Most recent should be first (loan2 has later appliedAt)
    loan_ids = [loan.applicationId for loan in user_loans]
    assert loan_ids.index(loan2.applicationId) < loan_ids.index(loan1.applicationId)


@pytest.mark.asyncio
async def test_get_all_loans(loan_repo, db_session, sample_user):
    """Test getting all loan applications."""
    # Create loans
    for i in range(3):
        loan = LoanApplication(
            userId=sample_user.userId,
            loanType=LoanType.PERSONAL,
            requestedAmount=Decimal(f"{10000 + i * 1000}.00"),
            tenure=12,
            purpose=f"Loan {i}"
        )
        db_session.add(loan)
    await db_session.flush()
    
    all_loans = await loan_repo.get_all_loans()
    
    assert len(all_loans) >= 3


@pytest.mark.asyncio
async def test_update_status(loan_repo, sample_loan):
    """Test updating loan application status."""
    await loan_repo.updateStatus(sample_loan.applicationId, LoanStatus.APPROVED)
    
    updated_loan = await loan_repo.findById(sample_loan.applicationId)
    
    assert updated_loan.status == LoanStatus.APPROVED
    assert updated_loan.processedAt is not None


@pytest.mark.asyncio
async def test_loan_type_persistence(loan_repo, sample_user, db_session):
    """Test different loan types are persisted correctly."""
    loan_types = [LoanType.PERSONAL, LoanType.HOME, LoanType.VEHICLE, LoanType.EDUCATION]
    
    for loan_type in loan_types:
        loan = LoanApplication(
            userId=sample_user.userId,
            loanType=loan_type,
            requestedAmount=Decimal("10000.00"),
            tenure=12,
            purpose=f"Test {loan_type.value}"
        )
        db_session.add(loan)
    await db_session.flush()
    
    all_loans = await loan_repo.findByUserId(sample_user.userId)
    saved_types = {loan.loanType for loan in all_loans}
    
    for loan_type in loan_types:
        assert loan_type in saved_types


@pytest.mark.asyncio
async def test_loan_status_persistence(loan_repo, sample_user, db_session):
    """Test different loan statuses are persisted correctly."""
    statuses = [LoanStatus.DRAFT, LoanStatus.SUBMITTED, LoanStatus.UNDER_REVIEW, LoanStatus.APPROVED]
    
    for status in statuses:
        loan = LoanApplication(
            userId=sample_user.userId,
            loanType=LoanType.PERSONAL,
            requestedAmount=Decimal("10000.00"),
            tenure=12,
            purpose="Test",
            status=status
        )
        db_session.add(loan)
    await db_session.flush()
    
    all_loans = await loan_repo.findByUserId(sample_user.userId)
    saved_statuses = {loan.status for loan in all_loans}
    
    for status in statuses:
        assert status in saved_statuses
