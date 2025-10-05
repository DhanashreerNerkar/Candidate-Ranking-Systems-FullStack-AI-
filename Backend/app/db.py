# Backend/app/db.py
import os
from typing import Optional
from pymongo import MongoClient

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DBNAME = os.getenv("MONGO_DBNAME", "Candidatesdb")
CANDIDATES_COLLECTION = os.getenv("CANDIDATES_COLLECTION", "candidate")
JOBS_COLLECTION = os.getenv("JOBS_COLLECTION", "job")

_client: Optional[MongoClient] = None

def get_client() -> MongoClient:
    global _client
    if _client is None:
        _client = MongoClient(MONGO_URI)
    return _client

def get_db():
    return get_client()[MONGO_DBNAME]
