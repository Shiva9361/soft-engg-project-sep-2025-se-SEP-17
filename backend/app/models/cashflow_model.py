from sqlalchemy import Column, String, Date, Float
from app.database import Base

class CashFlow(Base):
    __tablename__ = "cashflow"

    dataId = Column(String, primary_key=True, index=True)
    branchId = Column(String, index=True)
    date = Column(Date, index=True)
    cashInflow = Column(Float)
    cashOutflow = Column(Float)
    closingBalance = Column(Float)
