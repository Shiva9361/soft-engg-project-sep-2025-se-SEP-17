# File: app/schemas/leave_schema.py

from pydantic import BaseModel, Field
from datetime import date, datetime
from typing import Optional

# --- Input Schemas ---

class LeaveRequestCreate(BaseModel):
    """Schema for submitting a new leave request."""
    start_date: date = Field(..., description="Start date of the leave.")
    end_date: date = Field(..., description="End date of the leave.")
    reason: Optional[str] = Field(None, description="Optional reason for the leave.")
    

# --- Output Schemas ---

class LeaveRequestResponse(BaseModel):
    """Schema for returning a submitted leave request."""
    id: int
    employee_id: int
    start_date: date
    end_date: date
    reason: Optional[str]
    requested_at: datetime

    class Config:
        from_attributes = True # Use 'from_attributes' instead of 'orm_mode' for Pydantic V2