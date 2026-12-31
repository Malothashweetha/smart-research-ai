from pymongo import MongoClient
from app.core.config import settings
client = MongoClient(settings.mongo_uri, serverSelectionTimeoutMS=3000)
db = client[settings.database_name]
