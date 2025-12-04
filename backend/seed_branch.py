import asyncio
from faker import Faker
from sqlalchemy.ext.asyncio import AsyncSession
import random
from datetime import datetime, timezone
import string

# --- PROJECT IMPORTS ---
from app.database import AsyncSessionLocal, engine, Base
from app.models.branch_model import Branch, BranchCrowdData
from app.enums.branch_enum import CrowdLevel

# --- CONFIGURATION ---
NUM_BRANCHES_TO_ADD = 3 # Add 3 new branches
# --- ---------------- ---

fake = Faker()

# --- 1. UTILITY FUNCTIONS (Needed for consistent timestamps) ---

def naive_utcnow() -> datetime:
    """Helper function to create timezone-naive UTC datetime."""
    return datetime.now(timezone.utc).replace(tzinfo=None)

# --- 2. BRANCH GENERATION ---

def generate_branch_data(index: int) -> Branch:
    """Generates a single Branch model instance with location data."""
    BASE_LAT = 30.7333
    BASE_LON = 76.7794

    # Create slight offsets for nearby branches
    lat_offset = random.uniform(-0.05, 0.05)
    lon_offset = random.uniform(-0.05, 0.05)
    
    unique_suffix = random.randint(100, 999) 
    unique_city_part = fake.city_prefix() # e.g., 'Port' or 'New'
    
    # Use a combination of Faker's unique elements and a random number 
    # to ensure uniqueness across multiple seed runs.
    branch_name = f"Branch {unique_city_part} {chr(65 + index)} #{unique_suffix}"
    
    return Branch(
        branchName=branch_name,
        address=fake.address(),
        latitude=BASE_LAT + lat_offset,
        longitude=BASE_LON + lon_offset,
        contactNumber=fake.phone_number(),
        workingHours={"Mon-Fri": "9:00 AM - 5:00 PM", "Sat": "9:00 AM - 1:00 PM"},
        services=["ATM", "Loans", "Advisory", "Deposits"]
    )

def generate_initial_crowd_data(branch_id: int) -> BranchCrowdData:
    """Creates initial (latest) crowd data for a branch."""
    level = random.choice(list(CrowdLevel))
    
    wait_time_map = {
        CrowdLevel.LOW: random.randint(1, 5),
        CrowdLevel.MODERATE: random.randint(5, 15),
        CrowdLevel.HIGH: random.randint(15, 30),
        CrowdLevel.VERY_HIGH: random.randint(30, 60),
    }
    
    return BranchCrowdData(
        branchId=branch_id,
        timestamp=naive_utcnow(),
        crowdLevel=level,
        predictedWaitTime=wait_time_map.get(level, 5),
        occupancyRate=random.uniform(0.1, 0.9)
    )

# --- 3. FOCUSED SEEDING FUNCTION ---

async def seed_branches_only():
    """Seeds only new Branch and BranchCrowdData records without touching other tables."""
    print(f"--- Starting Focused Branch Seeding ({NUM_BRANCHES_TO_ADD} new branches) ---")
    
    new_branches = []
    new_crowd_data = []

    async with AsyncSessionLocal() as session:
        # Generate and insert new branches
        for i in range(NUM_BRANCHES_TO_ADD):
            branch = generate_branch_data(i + 1) # Use index for unique name
            session.add(branch)
            new_branches.append(branch)
        
        # Flush to get primary keys (branchId) assigned by the database
        await session.flush() 
        
        # Generate crowd data linked to the new branch IDs
        for branch in new_branches:
            await session.refresh(branch) # Get the generated branchId
            crowd = generate_initial_crowd_data(branch.branchId)
            new_crowd_data.append(crowd)
            
        session.add_all(new_crowd_data)
        
        # Final Commit
        await session.commit()

        print(f"✅ Focused Seeding complete. Added {len(new_branches)} new branches and {len(new_crowd_data)} crowd data records.")

# --- 4. EXECUTION BLOCK ---
if __name__ == "__main__":
    # NOTE: This only works if your tables are already created!
    asyncio.run(seed_branches_only())