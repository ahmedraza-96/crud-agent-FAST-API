"""
CRUD service for handling database operations with MongoDB.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
import logging
from bson import ObjectId

from ..config.database import get_collection
from ..models.schemas import RecordCreate, RecordUpdate, RecordInDB, RecordResponse

logger = logging.getLogger(__name__)

class CRUDService:
    """Service class for CRUD operations on records."""

    def __init__(self, collection_name: str = "records"):
        self.collection_name = collection_name
        self.collection = get_collection(collection_name)

    async def create_record(self, record_data: RecordCreate) -> RecordResponse:
        """
        Create a new record in the database.

        Args:
            record_data: The record data to create

        Returns:
            The created record

        Raises:
            Exception: If creation fails
        """
        try:
            # Convert Pydantic model to dict
            record_dict = record_data.dict()

            # Add timestamps
            current_time = datetime.utcnow()
            record_dict["created_at"] = current_time
            record_dict["updated_at"] = current_time

            # Insert into database
            result = await self.collection.insert_one(record_dict)

            if not result.inserted_id:
                raise Exception("Failed to insert record")

            # Fetch the created record
            created_record = await self.collection.find_one({"_id": result.inserted_id})

            if not created_record:
                raise Exception("Failed to retrieve created record")

            logger.info(f"Created record with ID: {result.inserted_id}")
            return RecordResponse(**created_record)

        except Exception as e:
            logger.error(f"Error creating record: {e}")
            raise

    async def get_record_by_id(self, record_id: str) -> Optional[RecordResponse]:
        """
        Get a record by its ID.

        Args:
            record_id: The ID of the record to retrieve

        Returns:
            The record if found, None otherwise
        """
        try:
            # Handle both string IDs and ObjectId
            if ObjectId.is_valid(record_id):
                query = {"_id": ObjectId(record_id)}
            else:
                query = {"_id": record_id}

            record = await self.collection.find_one(query)

            if record:
                return RecordResponse(**record)
            return None

        except Exception as e:
            logger.error(f"Error retrieving record {record_id}: {e}")
            raise

    async def get_records(
        self,
        page: int = 1,
        per_page: int = 10,
        name_filter: Optional[str] = None,
        search_term: Optional[str] = None
    ) -> List[RecordResponse]:
        """
        Get a list of records with optional filtering and pagination.

        Args:
            page: Page number (1-based)
            per_page: Number of records per page
            name_filter: Filter by name (partial match)
            search_term: General search term

        Returns:
            List of records
        """
        try:
            # Build query
            query = {}

            if name_filter:
                query["name"] = {"$regex": name_filter, "$options": "i"}

            if search_term:
                query["$or"] = [
                    {"name": {"$regex": search_term, "$options": "i"}},
                    {"description": {"$regex": search_term, "$options": "i"}}
                ]

            # Calculate skip value for pagination
            skip = (page - 1) * per_page

            # Get records with pagination
            cursor = self.collection.find(query).skip(skip).limit(per_page)
            records = await cursor.to_list(length=None)

            # Convert to response models
            return [RecordResponse(**record) for record in records]

        except Exception as e:
            logger.error(f"Error retrieving records: {e}")
            raise

    async def get_total_count(
        self,
        name_filter: Optional[str] = None,
        search_term: Optional[str] = None
    ) -> int:
        """
        Get total count of records matching the filter criteria.

        Args:
            name_filter: Filter by name
            search_term: General search term

        Returns:
            Total count of matching records
        """
        try:
            # Build query (same logic as get_records)
            query = {}

            if name_filter:
                query["name"] = {"$regex": name_filter, "$options": "i"}

            if search_term:
                query["$or"] = [
                    {"name": {"$regex": search_term, "$options": "i"}},
                    {"description": {"$regex": search_term, "$options": "i"}}
                ]

            total = await self.collection.count_documents(query)
            return total

        except Exception as e:
            logger.error(f"Error counting records: {e}")
            raise

    async def update_record(
        self,
        record_id: str,
        update_data: RecordUpdate
    ) -> Optional[RecordResponse]:
        """
        Update an existing record.

        Args:
            record_id: The ID of the record to update
            update_data: The data to update

        Returns:
            The updated record if found, None otherwise
        """
        try:
            # Handle both string IDs and ObjectId
            if ObjectId.is_valid(record_id):
                query = {"_id": ObjectId(record_id)}
            else:
                query = {"_id": record_id}

            # Convert update data to dict, excluding None values
            update_dict = update_data.dict(exclude_none=True)

            if not update_dict:
                raise ValueError("No fields to update")

            # Add updated timestamp
            update_dict["updated_at"] = datetime.utcnow()

            # Update the record
            result = await self.collection.update_one(
                query,
                {"$set": update_dict}
            )

            if result.matched_count == 0:
                return None

            # Fetch the updated record
            updated_record = await self.collection.find_one(query)

            if updated_record:
                logger.info(f"Updated record with ID: {record_id}")
                return RecordResponse(**updated_record)

            return None

        except Exception as e:
            logger.error(f"Error updating record {record_id}: {e}")
            raise

    async def delete_record(self, record_id: str) -> bool:
        """
        Delete a record by its ID.

        Args:
            record_id: The ID of the record to delete

        Returns:
            True if deleted, False if not found
        """
        try:
            # Handle both string IDs and ObjectId
            if ObjectId.is_valid(record_id):
                query = {"_id": ObjectId(record_id)}
            else:
                query = {"_id": record_id}

            result = await self.collection.delete_one(query)

            if result.deleted_count > 0:
                logger.info(f"Deleted record with ID: {record_id}")
                return True

            return False

        except Exception as e:
            logger.error(f"Error deleting record {record_id}: {e}")
            raise

    async def record_exists(self, record_id: str) -> bool:
        """
        Check if a record exists by its ID.

        Args:
            record_id: The ID of the record to check

        Returns:
            True if exists, False otherwise
        """
        try:
            if ObjectId.is_valid(record_id):
                query = {"_id": ObjectId(record_id)}
            else:
                query = {"_id": record_id}

            count = await self.collection.count_documents(query, limit=1)
            return count > 0

        except Exception as e:
            logger.error(f"Error checking if record exists {record_id}: {e}")
            return False

# Global CRUD service instance (lazy initialization)
_crud_service_instance = None

def get_crud_service():
    """Get or create the CRUD service instance."""
    global _crud_service_instance
    if _crud_service_instance is None:
        _crud_service_instance = CRUDService()
    return _crud_service_instance

# For backward compatibility, keep the old name but make it lazy
crud_service = None
