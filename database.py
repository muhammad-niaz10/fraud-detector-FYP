from motor.motor_asyncio import AsyncIOMotorClient

from dotenv import load_dotenv
import os

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL") or os.getenv("MONGODB_URI") or os.getenv("MONGO_URI")

if not MONGODB_URL:
    print("WARNING: No MONGODB_URL, MONGODB_URI, or MONGO_URI found in environment variables!")
    # Using localhost as a non-breaking fallback for some environments, but it will likely timeout.
    MONGODB_URL = "mongodb://localhost:27017"

client = AsyncIOMotorClient(MONGODB_URL)

db = client["test"]

progress = db["progresses"]
users = db["users"]
fraud_updates = db["fraud_updates"]
notifications = db["notifications"]
