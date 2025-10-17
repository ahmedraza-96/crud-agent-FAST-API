"""
Database configuration for MongoDB connection using Motor (async MongoDB driver).
"""

import os
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ServerSelectionTimeoutError
import logging

logger = logging.getLogger(__name__)

class Database:
    """Database configuration and connection management."""

    def __init__(self):
        self.client: AsyncIOMotorClient = None
        self.database = None
        self.mongodb_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
        self.database_name = os.getenv("DATABASE_NAME", "ai_agent_db")

    async def connect(self):
        """Create database connection."""
        try:
            self.client = AsyncIOMotorClient(self.mongodb_url)
            self.database = self.client[self.database_name]

            # Test the connection
            await self.client.admin.command('ping')
            logger.info(f"Connected to MongoDB: {self.mongodb_url}")
            logger.info(f"Using database: {self.database_name}")

        except ServerSelectionTimeoutError as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error connecting to MongoDB: {e}")
            raise

    async def disconnect(self):
        """Close database connection."""
        if self.client:
            self.client.close()
            logger.info("Disconnected from MongoDB")

    def get_database(self):
        """Get the database instance."""
        if not self.database:
            raise RuntimeError("Database not connected. Call connect() first.")
        return self.database

    def get_collection(self, collection_name: str):
        """Get a collection from the database."""
        database = self.get_database()
        return database[collection_name]

# Global database instance
db_instance = Database()

async def connect_to_mongo():
    """Connect to MongoDB."""
    await db_instance.connect()

async def close_mongo_connection():
    """Close MongoDB connection."""
    await db_instance.disconnect()

def get_database():
    """Get database instance."""
    return db_instance.get_database()

def get_collection(collection_name: str):
    """Get collection instance."""
    return db_instance.get_collection(collection_name)
