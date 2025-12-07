import pytest

from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal
from datetime import datetime

from app.repository.branch_repository import BranchRepository, haversine
from app.models.branch_model import Branch


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
async def branch_repo(db_session: AsyncSession):
    return BranchRepository(db_session)


@pytest.fixture
async def sample_branch(db_session: AsyncSession):
    branch = Branch(
        branchName="Main Branch",
        address="123 Main St, Mumbai, Maharashtra 400001",
        latitude=19.0760,
        longitude=72.8777,
        workingHours={"Monday-Friday": "9:00 AM - 5:00 PM"},
        services=["Deposits", "Withdrawals"],
        contactNumber="+91-22-12345678"
    )
    db_session.add(branch)
    await db_session.flush()
    await db_session.refresh(branch)
    return branch


# ---------------------------------------------------------------------------
# Haversine Distance Tests
# ---------------------------------------------------------------------------

def test_haversine_same_location():
    """Test haversine distance for same location."""
    distance = haversine(19.0760, 72.8777, 19.0760, 72.8777)
    assert distance == 0.0


def test_haversine_known_distance():
    """Test haversine with known distance."""
    # Mumbai to Pune (approximate)
    distance = haversine(19.0760, 72.8777, 18.5204, 73.8567)
    # Distance should be around 120-150 km
    assert 100 < distance < 200


# ---------------------------------------------------------------------------
# Branch Repository Tests
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_save_branch(branch_repo):
    """Test saving a new branch."""
    branch = Branch(
        branchName="South Branch",
        address="456 South St, Delhi 110001",
        latitude=28.6139,
        longitude=77.2090,
        workingHours={"Monday-Friday": "9:00 AM - 5:00 PM"},
        services=["Deposits"],
        contactNumber="01112345678"
    )
    
    saved_branch = await branch_repo.save(branch)
    
    assert saved_branch.branchId is not None
    assert saved_branch.branchName == "South Branch"


@pytest.mark.asyncio
async def test_find_by_id(branch_repo, sample_branch):
    """Test finding branch by ID."""
    found_branch = await branch_repo.findById(sample_branch.branchId)
    
    assert found_branch is not None
    assert found_branch.branchId == sample_branch.branchId
    assert found_branch.branchName == sample_branch.branchName


@pytest.mark.asyncio
async def test_find_by_id_not_found(branch_repo):
    """Test finding non-existent branch."""
    found_branch = await branch_repo.findById(99999)
    
    assert found_branch is None


@pytest.mark.asyncio
async def test_find_all(branch_repo, db_session):
    """Test finding all branches."""
    # Create multiple branches
    branches = [
        Branch(
            branchName=f"Branch {i}",
            address=f"{i} Street",
            latitude=20.0 + i,
            longitude=70.0 + i,
            workingHours={},
            services=[],
            contactNumber="0000000000"
        )
        for i in range(3)
    ]
    
    for branch in branches:
        db_session.add(branch)
    await db_session.flush()
    
    all_branches = await branch_repo.findAll()
    
    assert len(all_branches) >= 3


@pytest.mark.asyncio
async def test_find_nearby(branch_repo, db_session):
    """Test finding nearby branches using Haversine distance."""
    # Create branches at different locations
    branches = [
        Branch(branchName="Close", address="Nearby", latitude=19.0770, longitude=72.8787,
               workingHours={}, services=[], contactNumber="111"),  # ~1.4 km away
        Branch(branchName="Far", address="Distant", latitude=19.1760, longitude=72.9777,
               workingHours={}, services=[], contactNumber="222"),  # ~15 km away
    ]
    
    for branch in branches:
        db_session.add(branch)
    await db_session.flush()
    
    # Find branches within 5km of (19.0760, 72.8777)
    nearby = await branch_repo.findNearby(19.0760, 72.8777, 5.0)
    
    # Extract branch names from tuples (branch, distance)
    names = [b[0].branchName for b in nearby]
    assert "Close" in names
    assert "Far" not in names


@pytest.mark.asyncio
async def test_coordinate_precision(branch_repo, sample_branch):
    """Test that coordinates are preserved with precision."""
    found_branch = await branch_repo.findById(sample_branch.branchId)
    
    assert abs(found_branch.latitude - 19.0760) < 0.0001
    assert abs(found_branch.longitude - 72.8777) < 0.0001
