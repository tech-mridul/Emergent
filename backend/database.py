from motor.motor_asyncio import AsyncIOMotorClient
import os
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class Database:
    client: Optional[AsyncIOMotorClient] = None
    database = None

db_instance = Database()

async def get_database():
    return db_instance.database

async def connect_to_mongo():
    """Create database connection"""
    try:
        db_instance.client = AsyncIOMotorClient(os.environ['MONGO_URL'])
        db_instance.database = db_instance.client[os.environ['DB_NAME']]
        logger.info("Connected to MongoDB successfully")
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise

async def close_mongo_connection():
    """Close database connection"""
    if db_instance.client:
        db_instance.client.close()
        logger.info("MongoDB connection closed")

# Collection names
COLLECTIONS = {
    "users": "users",
    "quests": "quests", 
    "user_quest_progress": "user_quest_progress",
    "badges": "badges",
    "user_badges": "user_badges",
    "ai_recommendations": "ai_recommendations",
    "farming_tips": "farming_tips"
}