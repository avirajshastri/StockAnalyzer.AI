from pymongo import AsyncMongoClient
import os
from dotenv import load_dotenv

load_dotenv()
mongodb_url = os.getenv("MONGODB_URL")

mongo_client: AsyncMongoClient = AsyncMongoClient(mongodb_url)