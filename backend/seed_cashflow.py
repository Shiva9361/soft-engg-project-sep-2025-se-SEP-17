import asyncio
import random
import uuid
from datetime import date, timedelta
import sys
import os

# Add backend to path
sys.path.append(os.getcwd())

from app.database import engine, Base, AsyncSessionLocal
from app.models.cashflow_model import CashFlow

async def seed_cashflow():
    print("--- Seeding Cash Flow Data ---")
    
    # 1. Create Table
    async with engine.begin() as conn:
        print("Creating cashflow table...")
        # We only create the cashflow table here to avoid dropping other data
        # In a real migration, we would use alembic
        await conn.run_sync(Base.metadata.create_all)

    # 2. Insert Data
    async with AsyncSessionLocal() as session:
        # Check if data exists
        # For simplicity in this dev script, we might clear old data for this branch
        # But create_all is safe.
        
        print("Generating data for BR-001...")
        today = date.today()
        data_to_insert = []
        
        balance = 100000.0
        # Generate 90 days of history
        for i in range(90):
            d = today - timedelta(days=90 - i)
            inflow = random.uniform(5000, 20000)
            outflow = random.uniform(3000, 18000)
            balance += inflow - outflow
            
            data_to_insert.append(CashFlow(
                dataId=str(uuid.uuid4()),
                branchId="BR-001",
                date=d,
                cashInflow=round(inflow, 2),
                cashOutflow=round(outflow, 2),
                closingBalance=round(balance, 2)
            ))
            
        session.add_all(data_to_insert)
        await session.commit()
        print(f"Inserted {len(data_to_insert)} records.")

if __name__ == "__main__":
    asyncio.run(seed_cashflow())
