from sqlalchemy import Column, Integer, String, Enum as SQLEnum, Float, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from typing import Optional, Dict, List, Any

from ..database import Base
from ..enums.branch_enum import CrowdLevel

def naive_utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)

# C: Branch
class Branch(Base):
    __tablename__ = "branches"

    # UML Fields: branchId, branchName, address, latitude, longitude, workingHours, services, contactNumber
    branchId: Mapped[int] = mapped_column("id", primary_key=True)
    branchName: Mapped[str] = mapped_column(String, index=True)
    address: Mapped[str] = mapped_column(Text)
    
    # Location
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    
    # Details (Using JSON type for complex Python objects)
    workingHours: Mapped[Dict[str, str]] = mapped_column(JSON) # Map in UML
    services: Mapped[List[str]] = mapped_column(JSON) # List<String> in UML
    contactNumber: Mapped[str] = mapped_column(String)
    
    # Relationship to Crowd Data
    crowd_data: Mapped[List["BranchCrowdData"]] = relationship("BranchCrowdData", back_populates="branch")

    def __repr__(self) -> str:
        return f"<Branch(id={self.branchId}, name='{self.branchName}')>"

# C: BranchCrowdData
class BranchCrowdData(Base):
    __tablename__ = "branch_crowd_data"

    # UML Fields: dataId, branchId, timestamp, crowdLevel, predictedWaitTime, occupancyRate
    dataId: Mapped[int] = mapped_column("id", primary_key=True)
    
    # Link to Branch
    branchId: Mapped[int] = mapped_column(ForeignKey("branches.id"), index=True)
    
    timestamp: Mapped[datetime] = mapped_column("timestamp", DateTime, default=naive_utcnow)
    crowdLevel: Mapped[CrowdLevel] = mapped_column(SQLEnum(CrowdLevel))
    predictedWaitTime: Mapped[int] = mapped_column(Integer) # Integer in UML
    occupancyRate: Mapped[float] = mapped_column(Float)
    
    # Relationships
    branch: Mapped["Branch"] = relationship(Branch, back_populates="crowd_data")
    
    def __repr__(self) -> str:
        return f"<CrowdData(branch={self.branchId}, level='{self.crowdLevel}')>"