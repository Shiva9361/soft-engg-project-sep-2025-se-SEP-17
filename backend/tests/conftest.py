import sys
import pathlib
import asyncio
import os
import tempfile
import pytest
from httpx import AsyncClient
from httpx import ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Ensure the `backend` directory is on sys.path so `import app` works when pytest
# is invoked from the repository root. This must be done before importing `app`.
BACKEND_DIR = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

# Use a temporary sqlite file DB for tests (avoids in-memory connection problems)
TEST_DB_FILE = os.path.join(tempfile.gettempdir(), "test_db.sqlite")
TEST_DATABASE_URL = f"sqlite+aiosqlite:///{TEST_DB_FILE}"

# Make tests use the test sqlite DB for any module that reads settings at import time.
os.environ.setdefault("DATABASE_URL", TEST_DATABASE_URL)

# Provide minimal defaults for other required environment variables so app imports
# and pydantic Settings validation succeed in the test environment.
os.environ.setdefault("POSTGRES_USER", "test")
os.environ.setdefault("POSTGRES_PASSWORD", "test")
os.environ.setdefault("POSTGRES_HOST", "localhost")
os.environ.setdefault("POSTGRES_PORT", "5432")
os.environ.setdefault("POSTGRES_DB", "testdb")
os.environ.setdefault("GROQ_API_KEY", "test-groq")
os.environ.setdefault("GEOAPIFY_API_KEY", "test-geo")
os.environ.setdefault("ALPHA_VANTAGE_API_KEY", "test-alpha")

# Now safe to import the FastAPI app and DB helpers
from app.main import app
from app.database import Base, get_db
from app.config import settings

# Create async engine for tests
test_engine = create_async_engine(TEST_DATABASE_URL, echo=False, future=True)
TestSessionLocal = sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)

# Override get_db dependency
async def override_get_db():
    async with TestSessionLocal() as session:
        yield session

@pytest.fixture(scope="session", autouse=True)
def event_loop():
    """Create a session-level event loop for pytest-asyncio."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session", autouse=True)
async def prepare_database():
    """Create the database schema before tests and drop after tests."""
    # ensure any previous test DB file removed
    try:
        if os.path.exists(TEST_DB_FILE):
            os.remove(TEST_DB_FILE)
    except OSError:
        pass

    # Create tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

    # Teardown: dispose engine and remove test file
    await test_engine.dispose()
    try:
        if os.path.exists(TEST_DB_FILE):
            os.remove(TEST_DB_FILE)
    except OSError:
        pass

@pytest.fixture()
async def db_session():
    """Provides a clean database session for each test."""
    # Dispose of existing engine connections
    await test_engine.dispose()
    
    # Clear and recreate database before each test
    try:
        if os.path.exists(TEST_DB_FILE):
            os.remove(TEST_DB_FILE)
    except OSError:
        pass
    
    # Recreate tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Provide session
    async with TestSessionLocal() as session:
        yield session
        
    # Dispose connections after test
    await test_engine.dispose()

@pytest.fixture()
async def client():
    """An httpx AsyncClient with dependency override applied."""
    # Apply dependency override
    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as ac:
        yield ac

    # Clear overrides after each test
    app.dependency_overrides.clear()