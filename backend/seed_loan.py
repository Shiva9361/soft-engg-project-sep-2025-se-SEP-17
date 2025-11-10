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
from app.models.loan_model import LoanApplication # <-- NEW IMPORT
from app.enums.user_enum import UserRole
from app.enums.account_enum import AccountType
from app.enums.transaction_enum import TransactionType
from app.enums.loan_enum import LoanType, LoanStatus # <-- NEW IMPORT

# --- CONFIGURATION ---
NUM_USERS = 100
MIN_ACCOUNTS_PER_USER = 1
MAX_ACCOUNTS_PER_USER = 2
MIN_TRANSACTIONS_PER_ACCOUNT = 5
MAX_TRANSACTIONS_PER_ACCOUNT = 15
MIN_LOANS_PER_USER = 0
MAX_LOANS_PER_USER = 3 # To populate loan history and pending loans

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

# --- 2. USER, ACCOUNT, TRANSACTION GENERATION (Functions remain the same) ---

def generate_user_data(index: int) -> User:
    # (User generation logic remains the same)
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
    password_hash = ADMIN_HASH
    return User(
        username=username_base, email=email, passwordHash=password_hash,
        role=role, createdAt=naive_utcnow(), lastLogin=None
    )

def create_initial_account(user_id: int) -> Account:
    # (Account generation logic remains the same)
    return Account(
        userId=user_id, accountNumber=generate_account_number(),
        accountType=AccountType.SAVINGS,
        balance=Decimal(random.randint(5000, 50000)),
        openedAt=naive_utcnow()
    )

def create_random_transaction(user_id: int, account: Account, is_debit: bool) -> Transaction:
    # (Transaction generation logic remains the same)
    amount = Decimal(random.randint(100, 5000))
    tx_type = TransactionType.DEBIT if is_debit else TransactionType.CREDIT
    
    # Adjust balance in-place
    if is_debit:
        account.balance -= amount
    else:
        account.balance += amount
    
    if account.balance < 0 and is_debit:
        account.balance += amount
        amount = Decimal(0)
        
    source_id = account.accountId if is_debit else None
    target_id = None if is_debit else account.accountId
    
    description = fake.word().capitalize() + (" Withdrawal" if is_debit else " Deposit")
    category = "General Expense" if is_debit else "Salary/Income"
    time_offset = random.randint(1, 30)
    timestamp = naive_utcnow() - timedelta(days=time_offset)

    return Transaction(
        userId=user_id, sourceAccountId=source_id, targetAccountId=target_id,
        amount=amount, type=tx_type, category=category, description=description,
        timestamp=timestamp
    )

# --- 3. LOAN APPLICATION GENERATION (NEW) ---

def create_loan_application(user_id: int) -> LoanApplication:
    """Generates a single Loan Application."""
    
    # Simulate a distribution of statuses: most are SUBMITTED or APPROVED/REJECTED
    status_choices = [LoanStatus.SUBMITTED] * 4 + [LoanStatus.APPROVED] * 3 + [LoanStatus.REJECTED] * 2 + [LoanStatus.UNDER_REVIEW] * 1
    status = random.choice(status_choices)
    
    loan_type = random.choice(list(LoanType))
    requested_amount = Decimal(random.randint(50000, 500000))
    tenure = random.choice([12, 24, 36, 60, 120])
    purpose = fake.catch_phrase()

    processed_at = naive_utcnow() if status in [LoanStatus.APPROVED, LoanStatus.REJECTED] else None
    risk_score = random.uniform(0.1, 0.9) if processed_at else None
    
    return LoanApplication(
        userId=user_id,
        loanType=loan_type,
        requestedAmount=requested_amount,
        tenure=tenure,
        purpose=purpose,
        status=status,
        appliedAt=naive_utcnow() - timedelta(days=random.randint(1, 60)),
        processedAt=processed_at,
        riskScore=risk_score
    )

# --- 4. MAIN SEEDING FUNCTION ---

async def seed_all():
    """Drops, creates, and seeds Users, Accounts, Transactions, and Loans."""
    print("--- Starting Database Seeding ---")
    
    # 1. Drop and Recreate Tables
    async with engine.begin() as conn:
        print("1. Dropping existing tables...")
        await conn.run_sync(Base.metadata.drop_all)
        print("2. Creating all tables...")
        from app.models import user_model, account_model, transaction_model, loan_model
        await conn.run_sync(Base.metadata.create_all)
        
    all_transactions = []
    all_loans = []
    
    # 2. Generate and Insert Users
    async with AsyncSessionLocal() as session:
        users = [generate_user_data(i) for i in range(NUM_USERS)]
        session.add_all(users)
        await session.commit()
        
        # Reload users to get assigned IDs
        for user in users:
            await session.refresh(user)
        
        # 3. Generate Accounts, Transactions, and Loans
        for user in users:
            # --- Accounts & Transactions ---
            num_accounts = random.randint(MIN_ACCOUNTS_PER_USER, MAX_ACCOUNTS_PER_USER)
            
            for _ in range(num_accounts):
                account = create_initial_account(user.userId)
                session.add(account)
                await session.flush()
                await session.refresh(account)
                
                num_transactions = random.randint(MIN_TRANSACTIONS_PER_ACCOUNT, MAX_TRANSACTIONS_PER_ACCOUNT)
                
                for tx_index in range(num_transactions):
                    is_debit = random.choice([True, False]) if tx_index > 0 else False
                    tx = create_random_transaction(user.userId, account, is_debit)
                    all_transactions.append(tx)
                
                session.add(account) # Stage final balance update

            # --- Loans ---
            num_loans = random.randint(MIN_LOANS_PER_USER, MAX_LOANS_PER_USER)
            for _ in range(num_loans):
                loan = create_loan_application(user.userId)
                all_loans.append(loan)
        
        # 4. Insert all transactions and loans
        session.add_all(all_transactions)
        session.add_all(all_loans)
        
        print(f"3. Inserting {NUM_USERS} users, {len(users) * 1.5:.0f} accounts, {len(all_transactions)} transactions, and {len(all_loans)} loans...")
        await session.commit()

        print(f"✅ Seeding complete. Total Loans: {len(all_loans)}.")

# --- 5. EXECUTION BLOCK ---
if __name__ == "__main__":
    asyncio.run(seed_all())