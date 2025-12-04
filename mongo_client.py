import os
from pymongo import MongoClient

def get_mongo_client():
    mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    return MongoClient(mongo_uri)

def get_documents(db_name, collection_name):
    """
    Fetches all documents from a MongoDB collection.
    """
    client = get_mongo_client()
    db = client[db_name]
    collection = db[collection_name]
    
    # Return as list
    return list(collection.find())
