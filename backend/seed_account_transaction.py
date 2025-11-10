import asyncio
from faker import Faker
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal
import random
from datetime import datetime, timezone, timedelta
import string

# --- PROJECT IMPORTS ---
from app.database import AsyncSessionLocal, engine, Base
from app.models.user_model import User
from app.models.account_model import Account
from app.models.transaction_model import Transaction
from app.enums.user_enum import UserRole
from app.enums.account_enum import AccountType
from app.enums.transaction_enum import TransactionType
from app.security import get_password_hash # Assuming this now uses Argon2

# --- CONFIGURATION ---
NUM_USERS = 100
MIN_ACCOUNTS_PER_USER = 1
MAX_ACCOUNTS_PER_USER = 2
MIN_TRANSACTIONS_PER_ACCOUNT = 5
MAX_TRANSACTIONS_PER_ACCOUNT = 15

# Use the hardcoded hash for 'testpass123!' (bypassing the bcrypt issue)
ADMIN_HASH = "$2b$12$G8GW4EGMV5tA9W9SxtBp5OrbXIX.dSCeAaD20zgkyfcthyMPXdldy"
# --- ---------------- ---

fake = Faker()

# --- 1. UTILITY FUNCTIONS ---

def naive_utcnow() -> datetime:
    """Helper function to create timezone-naive UTC datetime."""
    return datetime.now(timezone.utc).replace(tzinfo=None)

def generate_account_number() -> str:
    """Generates a unique 10-digit account number."""
    return ''.join(random.choices(string.digits, k=10))

# --- 2. USER GENERATION ---

def generate_user_data(index: int) -> User:
    """Generates a single User model instance."""
    if index == 0:
        role = UserRole.ADMIN
    elif index < 5:
        role = UserRole.BRANCH_OFFICER
    elif index < 10:
        role = UserRole.EMPLOYEE
    else:
        role = UserRole.CUSTOMER

    first_name = fake.first_name()
    last_name = fake.last_name()
    username_base = f"{first_name.lower()}.{last_name.lower()}{index}"
    email = f"{username_base}@bank.com"
    
    # Use the hardcoded, pre-calculated hash
    password_hash = ADMIN_HASH
    
    return User(
        username=username_base,
        email=email,
        passwordHash=password_hash,
        role=role,
        createdAt=naive_utcnow(),
        lastLogin=None
    )

# --- 3. ACCOUNT AND TRANSACTION GENERATION ---

def create_initial_account(user_id: int) -> Account:
    """Creates a default SAVINGS account for a user."""
    return Account(
        userId=user_id,
        accountNumber=generate_account_number(),
        accountType=AccountType.SAVINGS,
        balance=Decimal(random.randint(5000, 50000)), # Start with some balance
        openedAt=naive_utcnow()
    )

def create_random_transaction(
    user_id: int, 
    account: Account, 
    is_debit: bool
) -> Transaction:
    """Creates a single DEBIT or CREDIT transaction."""
    amount = Decimal(random.randint(100, 5000))
    tx_type = TransactionType.DEBIT if is_debit else TransactionType.CREDIT
    
    # Adjust balance in-place (in memory)
    if is_debit:
        account.balance -= amount
        source_id = account.accountId
        target_id = None
    else:
        account.balance += amount
        source_id = None # External deposit (THIS REQUIRES sourceAccountId TO BE NULLABLE)
        target_id = account.accountId
    
    # Ensure balance doesn't go below zero (simple check)
    if account.balance < 0 and is_debit:
        account.balance += amount
        amount = Decimal(0)
        
    
    description = fake.word().capitalize() + (" Withdrawal" if is_debit else " Deposit")
    category = "General Expense" if is_debit else "Salary/Income"
    
    # Random timestamp within the last 30 days
    time_offset = random.randint(1, 30)
    timestamp = naive_utcnow() - timedelta(days=time_offset)

    if is_debit:
        # Debits always come from the account being tracked
        source_id = account.accountId
        target_id = None # External withdrawal
    else: # CREDIT
        # Credits always go into the account being tracked
        source_id = None # External deposit (THIS REQUIRES sourceAccountId TO BE NULLABLE)
        target_id = account.accountId

    return Transaction(
        userId=user_id,
        sourceAccountId=source_id,
        targetAccountId=target_id,
        amount=amount,
        type=tx_type,
        category=category,
        description=description,
        timestamp=timestamp
    )

# --- 4. MAIN SEEDING FUNCTION ---

async def seed_all():
    """Drops, creates, and seeds Users, Accounts, and Transactions."""
    print("--- Starting Database Seeding ---")
    
    # 1. Drop and Recreate Tables
    async with engine.begin() as conn:
        print("1. Dropping existing tables...")
        await conn.run_sync(Base.metadata.drop_all)
        print("2. Creating all tables...")
        from app.models import user_model, account_model, transaction_model # Ensure models are imported
        await conn.run_sync(Base.metadata.create_all)
        
    all_transactions = []
    
    # 2. Generate and Insert Users (synchronously for ID assignment)
    async with AsyncSessionLocal() as session:
        users = [generate_user_data(i) for i in range(NUM_USERS)]
        session.add_all(users)
        await session.commit()
        
        # Reload users to get assigned IDs
        for user in users:
                # Refresh updates the primary key attribute (userId) in place
                await session.refresh(user)
            # users[i].userId = users[i].id # Manually map SQLAlchemy ID to userId field for consistency
        
        # 3. Generate and Insert Accounts & Transactions
        for user in users:
            num_accounts = random.randint(MIN_ACCOUNTS_PER_USER, MAX_ACCOUNTS_PER_USER)
            
            for _ in range(num_accounts):
                account = create_initial_account(user.userId)
                session.add(account)
                await session.flush() # Flush to get accountId before transactions
                await session.refresh(account)
                
                # Generate transactions for the account
                num_transactions = random.randint(MIN_TRANSACTIONS_PER_ACCOUNT, MAX_TRANSACTIONS_PER_ACCOUNT)
                
                for tx_index in range(num_transactions):
                    # Ensure the first transaction is a CREDIT to establish initial balance safely
                    is_debit = random.choice([True, False]) if tx_index > 0 else False
                    
                    # Create the transaction and update account balance in memory
                    tx = create_random_transaction(user.userId, account, is_debit)
                    all_transactions.append(tx)

                # Update the account balance in the database session
                session.add(account) 
        
        # 4. Insert all transactions and commit everything
        session.add_all(all_transactions)
        
        print(f"3. Inserting {NUM_USERS} users, {len(users) * 1.5:.0f} accounts, and {len(all_transactions)} transactions...")
        await session.commit()

        print(f"✅ Seeding complete. Total Users: {NUM_USERS}. Total Transactions: {len(all_transactions)}.")

# --- 5. EXECUTION BLOCK ---
if __name__ == "__main__":
    asyncio.run(seed_all())