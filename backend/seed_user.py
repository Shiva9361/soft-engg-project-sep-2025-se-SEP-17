import asyncio
from faker import Faker
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import AsyncSessionLocal, engine, Base
from app.models.user_model import User
from app.enums.user_enum import UserRole

# --- CONFIGURATION ---
NUM_USERS = 100
# The hardcoded hash for the password 'testpass123!' 
# This bypasses the bcrypt/passlib internal error.
ADMIN_HASH = "$2b$12$G8GW4EGMV5tA9W9SxtBp5OrbXIX.dSCeAaD20zgkyfcthyMPXdldy"
# --- ---------------- ---

fake = Faker()

# --- 1. Utility for Naive UTC Time ---
from datetime import datetime, timezone
def naive_utcnow() -> datetime:
    """Helper function to create timezone-naive UTC datetime for database insertion."""
    return datetime.now(timezone.utc).replace(tzinfo=None)

# --- 2. Function to Generate Single User Data ---
def generate_user_data(index: int) -> User:
    """Generates a single User model instance with fake data."""
    
    # Determine role based on index to ensure specific roles are present
    if index == 0:
        role = UserRole.ADMIN
    elif index < 5:
        role = UserRole.BRANCH_OFFICER
    elif index < 10:
        role = UserRole.EMPLOYEE
    else:
        role = UserRole.CUSTOMER # The majority of users

    first_name = fake.first_name()
    last_name = fake.last_name()
    
    # Create a simple unique username and email
    username_base = f"{first_name.lower()}.{last_name.lower()}{index}"
    email = f"{username_base}@bank.com"
    
    # Use the hardcoded, pre-calculated hash for all users
    password_hash = ADMIN_HASH
    
    return User(
        username=username_base,
        email=email,
        passwordHash=password_hash,
        role=role,
        createdAt=naive_utcnow(),
        lastLogin=None
    )

# --- 3. Main Seeding Function ---
async def seed_users():
    """Drops existing tables, creates them, and inserts dummy user data."""
    print("--- Starting Database Seeding ---")
    
    # 1. Drop and Recreate Tables (ONLY USE FOR DEV/TESTING!)
    async with engine.begin() as conn:
        print("1. Dropping existing tables...")
        await conn.run_sync(Base.metadata.drop_all)
        print("2. Creating all tables...")
        # Ensure all models are imported so Base.metadata knows about them
        from app.models import user_model # Explicit import for metadata
        await conn.run_sync(Base.metadata.create_all)
        
    # 2. Generate and Insert Data
    async with AsyncSessionLocal() as session:
        users = [generate_user_data(i) for i in range(NUM_USERS)]
        session.add_all(users)
        
        print(f"3. Inserting {NUM_USERS} users into the database...")
        await session.commit()

        # Print summary
        admin_count = sum(1 for u in users if u.role == UserRole.ADMIN)
        customer_count = sum(1 for u in users if u.role == UserRole.CUSTOMER)
        print(f"✅ Seeding complete. All users share the password 'testpass123!'.")
        print(f"   - Total Users: {NUM_USERS}")
        print(f"   - Admin Users: {admin_count}")
        print(f"   - Customer Users: {customer_count}")

# --- 4. Execution Block ---
if __name__ == "__main__":
    asyncio.run(seed_users())