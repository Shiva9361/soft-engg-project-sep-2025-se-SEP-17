import asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import text

from .config import settings

# Create the asynchronous engine using the URL from config
engine = create_async_engine(
    settings.DATABASE_URL, 
    echo=True, # Set to False in production
    pool_size=10, # Recommended for connection pooling
    max_overflow=20 
)

# Configure the async session maker
AsyncSessionLocal = sessionmaker(
    autocommit=False, 
    autoflush=False, 
    bind=engine, 
    class_=AsyncSession, 
    expire_on_commit=False # Recommended for AsyncSession
)

Base = declarative_base()

# Dependency for database session
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

# --- Database Warmup Function ---
async def db_warmup():
    """
    Function to perform a simple database operation on startup to ensure 
    the connection pool is initialized and the database is reachable.
    """
    print("🚀 Starting database connection warmup...")
    
    # We use a simple, fast query that hits the database
    # and forces the connection pool to open connections.
    try:
        async with engine.begin() as conn:
            # Execute a simple query (SELECT 1 is standard for health checks)
            await conn.execute(text("SELECT 1"))
        print("✅ Database connection warmup complete.")
    except Exception as e:
        # In a real app, you might raise an exception here to halt startup
        print(f"❌ ERROR: Database warmup failed! {e}")
        # Optional: wait a bit and retry if this is an intermittent issue
        # await asyncio.sleep(5)

from app.models import user_model, account_model, transaction_model, loan_model, branch_model,admin_model, cheque_model, cashflow_model, leavereq_model


