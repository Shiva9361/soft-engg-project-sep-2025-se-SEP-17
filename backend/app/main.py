from .endpoints import cashflow, financial_advisory, chatbot
from .endpoints import users, accounts, transactions, loans, branchs, admin, cashflow, dashboard, cheque
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import FileResponse
from .database import Base, engine, db_warmup
from .config import settings
from fastapi.middleware.cors import CORSMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"Starting up {settings.PROJECT_NAME}...")

    # Run the database warmup
    # await db_warmup()

    yield

    print(f"Shutting down {settings.PROJECT_NAME}...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "FastAPI Banking Project is Running"}


@app.get("/swagger", include_in_schema=False)
async def get_openapi_yaml():
    return FileResponse("openapi.yaml", media_type="application/x-yaml")


app.include_router(users.router)
app.include_router(accounts.router)
app.include_router(transactions.router)
app.include_router(loans.router)
app.include_router(branchs.router)
app.include_router(admin.router)
app.include_router(cashflow.router)
app.include_router(financial_advisory.router)
app.include_router(chatbot.router)
app.include_router(dashboard.router)
app.include_router(cheque.router)
# uvicorn app.main:app --reload
# password for all - TestPass@123!

# alembic revision --autogenerate -m "Add new model"
# alembic upgrade head
