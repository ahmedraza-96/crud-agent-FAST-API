"""
Main FastAPI application for the AI Agent with MongoDB integration.
"""

from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from typing import List, Optional

from .config.database import connect_to_mongo, close_mongo_connection
from .models.schemas import (
    RecordCreate,
    RecordUpdate,
    RecordResponse,
    SuccessResponse,
    ErrorResponse,
    PaginationParams,
    RecordFilter
)
from .services.crud_service import get_crud_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown events."""
    # Startup
    logger.info("Starting up the AI Agent API...")
    await connect_to_mongo()
    yield
    # Shutdown
    logger.info("Shutting down the AI Agent API...")
    await close_mongo_connection()

# Create FastAPI application
app = FastAPI(
    title="AI Agent API",
    description="A Python-based AI agent with MongoDB integration for CRUD operations",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom exception handler for validation errors
@app.exception_handler(ValueError)
async def validation_exception_handler(request, exc: ValueError):
    """Handle validation errors."""
    logger.warning(f"Validation error: {exc}")
    return ErrorResponse(
        message="Validation Error",
        error_code="VALIDATION_ERROR",
        details={"error": str(exc)}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """Handle general exceptions."""
    logger.error(f"Unexpected error: {exc}")
    return ErrorResponse(
        message="Internal Server Error",
        error_code="INTERNAL_ERROR",
        details={"error": str(exc)}
    )

# Health check endpoint
@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {"message": "AI Agent API is running", "status": "healthy"}

@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check."""
    return {
        "status": "healthy",
        "service": "AI Agent API",
        "version": "1.0.0"
    }

# CRUD Endpoints

@app.post(
    "/add",
    response_model=SuccessResponse,
    tags=["Records"],
    summary="Add a new record",
    description="Create a new record in the database with the provided data."
)
async def add_record(record_data: RecordCreate) -> SuccessResponse:
    """
    Add a new record to the database.

    - **name**: Name of the record (required)
    - **description**: Description of the record (optional)
    - **data**: Additional data as key-value pairs (optional)
    """
    try:
        created_record = await get_crud_service().create_record(record_data)

        return SuccessResponse(
            message="Record created successfully",
            data={
                "record_id": str(created_record.id),
                "record": created_record.dict()
            }
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating record: {e}")
        raise HTTPException(status_code=500, detail="Failed to create record")

@app.put(
    "/update/{record_id}",
    response_model=SuccessResponse,
    tags=["Records"],
    summary="Update an existing record",
    description="Update an existing record with the provided data."
)
async def update_record(
    record_id: str,
    record_data: RecordUpdate
) -> SuccessResponse:
    """
    Update an existing record.

    - **record_id**: The ID of the record to update
    - **name**: New name for the record (optional)
    - **description**: New description for the record (optional)
    - **data**: New additional data (optional)
    """
    try:
        # Check if record exists
        existing_record = await get_crud_service().get_record_by_id(record_id)
        if not existing_record:
            raise HTTPException(status_code=404, detail="Record not found")

        # Update the record
        updated_record = await get_crud_service().update_record(record_id, record_data)

        if not updated_record:
            raise HTTPException(status_code=404, detail="Failed to update record")

        return SuccessResponse(
            message="Record updated successfully",
            data={
                "record_id": str(updated_record.id),
                "record": updated_record.dict()
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating record {record_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to update record")

@app.delete(
    "/delete/{record_id}",
    response_model=SuccessResponse,
    tags=["Records"],
    summary="Delete a record",
    description="Delete an existing record from the database."
)
async def delete_record(record_id: str) -> SuccessResponse:
    """
    Delete a record from the database.

    - **record_id**: The ID of the record to delete
    """
    try:
        # Check if record exists
        existing_record = await get_crud_service().get_record_by_id(record_id)
        if not existing_record:
            raise HTTPException(status_code=404, detail="Record not found")

        # Delete the record
        deleted = await get_crud_service().delete_record(record_id)

        if not deleted:
            raise HTTPException(status_code=404, detail="Failed to delete record")

        return SuccessResponse(
            message="Record deleted successfully",
            data={"record_id": record_id}
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting record {record_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete record")

@app.get(
    "/records/{record_id}",
    response_model=RecordResponse,
    tags=["Records"],
    summary="Get a record by ID",
    description="Retrieve a specific record by its ID."
)
async def get_record(record_id: str) -> RecordResponse:
    """
    Get a specific record by its ID.

    - **record_id**: The ID of the record to retrieve
    """
    try:
        record = await get_crud_service().get_record_by_id(record_id)

        if not record:
            raise HTTPException(status_code=404, detail="Record not found")

        return record

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving record {record_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve record")

@app.get(
    "/records",
    response_model=List[RecordResponse],
    tags=["Records"],
    summary="Get all records",
    description="Retrieve a list of records with optional filtering and pagination."
)
async def get_records(
    page: int = Query(1, gt=0, description="Page number (1-based)"),
    per_page: int = Query(10, gt=0, le=100, description="Number of records per page"),
    name: Optional[str] = Query(None, description="Filter by name (partial match)"),
    search: Optional[str] = Query(None, description="General search term")
):
    """
    Get a list of records with optional filtering and pagination.

    Query parameters:
    - **page**: Page number (default: 1)
    - **per_page**: Number of records per page (default: 10, max: 100)
    - **name**: Filter records by name (partial match, case-insensitive)
    - **search**: General search term (searches in name and description)
    """
    try:
        records = await get_crud_service().get_records(
            page=page,
            per_page=per_page,
            name_filter=name,
            search_term=search
        )

        return records

    except Exception as e:
        logger.error(f"Error retrieving records: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve records")

@app.get(
    "/records/count",
    tags=["Records"],
    summary="Get total count of records",
    description="Get the total count of records matching optional filter criteria."
)
async def get_records_count(
    name: Optional[str] = Query(None, description="Filter by name"),
    search: Optional[str] = Query(None, description="General search term")
):
    """
    Get the total count of records.

    Query parameters:
    - **name**: Filter by name (partial match)
    - **search**: General search term
    """
    try:
        total = await get_crud_service().get_total_count(
            name_filter=name,
            search_term=search
        )

        return {"total": total}

    except Exception as e:
        logger.error(f"Error counting records: {e}")
        raise HTTPException(status_code=500, detail="Failed to count records")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
