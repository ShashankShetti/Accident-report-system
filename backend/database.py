import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
DB_NAME = "accident_assist_db"

if not MONGODB_URI:
    print("WARNING: MONGODB_URI not found in environment variables")

class Database:
    client: AsyncIOMotorClient = None

db = Database()

async def get_database():
    return db.client[DB_NAME]

async def connect_to_mongo():
    db.client = AsyncIOMotorClient(MONGODB_URI)
    print("Connected to MongoDB")

async def close_mongo_connection():
    db.client.close()
    print("Closed MongoDB connection")
