"""
Unit tests for UserRepository.
Tests database operations for user management.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.repository.user_repository import UserRepository
from app.models.user_model import User
from app.enums.user_enum import UserRole


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
async def user_repo(db_session: AsyncSession):
    return UserRepository(db_session)


@pytest.fixture
async def sample_user(db_session: AsyncSession):
    user = User(
        username="testuser",
        email="test@example.com",
        passwordHash="hashed_password",
        role=UserRole.CUSTOMER
    )
    db_session.add(user)
    await db_session.flush()
    await db_session.refresh(user)
    return user


# ---------------------------------------------------------------------------
# User Repository Tests - CRUD Operations
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_save_user(user_repo):
    """Test saving a new user."""
    user = User(
        username="newuser",
        email="newuser@example.com",
        passwordHash="hashed_pass",
        role=UserRole.CUSTOMER
    )
    
    saved_user = await user_repo.save(user)
    
    assert saved_user.userId is not None
    assert saved_user.email == "newuser@example.com"
    assert saved_user.role == UserRole.CUSTOMER


@pytest.mark.asyncio
async def test_find_by_id(user_repo, sample_user):
    """Test finding user by ID."""
    found_user = await user_repo.findById(sample_user.userId)
    
    assert found_user is not None
    assert found_user.userId == sample_user.userId
    assert found_user.email == sample_user.email


@pytest.mark.asyncio
async def test_find_by_id_not_found(user_repo):
    """Test finding non-existent user."""
    found_user = await user_repo.findById(99999)
    
    assert found_user is None


@pytest.mark.asyncio
async def test_find_by_email(user_repo, sample_user):
    """Test finding user by email."""
    found_user = await user_repo.findByEmail(sample_user.email)
    
    assert found_user is not None
    assert found_user.email == sample_user.email
    assert found_user.userId == sample_user.userId


@pytest.mark.asyncio
async def test_find_by_email_not_found(user_repo):
    """Test finding user with non-existent email."""
    found_user = await user_repo.findByEmail("nonexistent@example.com")
    
    assert found_user is None


@pytest.mark.asyncio
async def test_get_all_users(user_repo, db_session):
    """Test fetching all users."""
    # Create multiple users
    users_data = [
        ("user1", "user1@example.com", UserRole.CUSTOMER),
        ("user2", "user2@example.com", UserRole.CUSTOMER),
        ("admin", "admin@example.com", UserRole.ADMIN)
    ]
    
    for username, email, role in users_data:
        user = User(username=username, email=email, passwordHash="pass", role=role)
        db_session.add(user)
    await db_session.flush()
    
    all_users = await user_repo.get_all_users()
    
    assert len(all_users) >= 3
    emails = [u.email for u in all_users]
    assert "user1@example.com" in emails
    assert "admin@example.com" in emails


@pytest.mark.asyncio
async def test_find_users_by_roles(user_repo, db_session):
    """Test filtering users by roles."""
    # Create users with different roles
    customer = User(username="customer", email="customer@example.com", passwordHash="pass", role=UserRole.CUSTOMER)
    admin = User(username="admin", email="admin@example.com", passwordHash="pass", role=UserRole.ADMIN)
    manager = User(username="manager", email="manager@example.com", passwordHash="pass", role=UserRole.BRANCH_OFFICER)
    
    db_session.add_all([customer, admin, manager])
    await db_session.flush()
    
    # Find only customers and admins
    users = await user_repo.find_users_by_roles([UserRole.CUSTOMER, UserRole.ADMIN])
    
    roles = [u.role for u in users]
    assert UserRole.CUSTOMER in roles
    assert UserRole.ADMIN in roles
    assert UserRole.BRANCH_OFFICER not in roles


@pytest.mark.asyncio
async def test_find_users_by_roles_with_pagination(user_repo, db_session):
    """Test role filtering with pagination."""
    # Create 5 customers
    for i in range(5):
        user = User(username=f"customer{i}", email=f"customer{i}@example.com", passwordHash="pass", role=UserRole.CUSTOMER)
        db_session.add(user)
    await db_session.flush()
    
    # Test pagination
    page1 = await user_repo.find_users_by_roles([UserRole.CUSTOMER], skip=0, limit=2)
    page2 = await user_repo.find_users_by_roles([UserRole.CUSTOMER], skip=2, limit=2)
    
    assert len(page1) == 2
    assert len(page2) == 2
    # Ensure no overlap
    page1_emails = {u.email for u in page1}
    page2_emails = {u.email for u in page2}
    assert len(page1_emails & page2_emails) == 0


@pytest.mark.asyncio
async def test_update_user(user_repo, sample_user):
    """Test updating user data."""
    sample_user.email = "updated@example.com"
    sample_user.role = UserRole.ADMIN
    
    updated_user = await user_repo.save(sample_user)
    
    assert updated_user.email == "updated@example.com"
    assert updated_user.role == UserRole.ADMIN
    
    # Verify persistence
    found_user = await user_repo.findById(sample_user.userId)
    assert found_user.email == "updated@example.com"


@pytest.mark.asyncio
async def test_delete_user(user_repo, sample_user):
    """Test deleting a user."""
    user_id = sample_user.userId
    
    await user_repo.delete(user_id)
    
    # Verify deletion
    found_user = await user_repo.findById(user_id)
    assert found_user is None


@pytest.mark.asyncio
async def test_delete_nonexistent_user(user_repo):
    """Test deleting non-existent user does not raise error."""
    # Should not raise an error
    await user_repo.delete(99999)
