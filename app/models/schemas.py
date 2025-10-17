"""
Pydantic models for data validation and API schemas.
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any
from datetime import datetime
import uuid

class RecordBase(BaseModel):
    """Base schema for record data."""
    name: str = Field(..., min_length=1, max_length=100, description="Name of the record")
    description: Optional[str] = Field(None, max_length=500, description="Description of the record")
    data: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional data as key-value pairs")

    @validator('name')
    def name_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError('Name cannot be empty or whitespace only')
        return v.strip()

class RecordCreate(RecordBase):
    """Schema for creating a new record."""
    pass

class RecordUpdate(BaseModel):
    """Schema for updating an existing record."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    data: Optional[Dict[str, Any]] = None

    @validator('name')
    def name_must_not_be_empty(cls, v):
        if v is not None and not v.strip():
            raise ValueError('Name cannot be empty or whitespace only')
        return v.strip() if v is not None else v

class RecordInDB(RecordBase):
    """Schema for record as stored in database."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class RecordResponse(RecordInDB):
    """Schema for API response."""
    pass

class RecordList(BaseModel):
    """Schema for list of records."""
    records: list[RecordResponse]
    total: int
    page: int
    per_page: int

class SuccessResponse(BaseModel):
    """Generic success response."""
    success: bool = True
    message: str
    data: Optional[Dict[str, Any]] = None

class ErrorResponse(BaseModel):
    """Generic error response."""
    success: bool = False
    message: str
    error_code: Optional[str] = None
    details: Optional[Dict[str, Any]] = None

# Query parameter models
class PaginationParams(BaseModel):
    """Pagination parameters."""
    page: int = Field(1, gt=0)
    per_page: int = Field(10, gt=0, le=100)

class RecordFilter(BaseModel):
    """Filter parameters for records."""
    name: Optional[str] = None
    search: Optional[str] = None  # General search term
