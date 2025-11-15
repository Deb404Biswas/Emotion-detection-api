# MongoDB connection
from dotenv import load_dotenv,find_dotenv
from pymongo import AsyncMongoClient
import os
from fastapi import HTTPException
from bson.objectid import ObjectId

try:
    load_dotenv(find_dotenv())
    mongo_password = os.environ.get("MONGO_PASS")
    connection_string = f"mongodb+srv://Debdwaipayan:{mongo_password}@internship.3kcwior.mongodb.net/?tls=true&tlsAllowInvalidCertificates=true&appName=Internship"
    client = AsyncMongoClient(connection_string)
    emotion_project_db=client["emotions-detection"]
    emotion_collection=emotion_project_db["emotions"]
    user_collection=emotion_project_db["users"]
except Exception as e:
    raise HTTPException(status_code=500,detail=f"Error:{e}")

class DatabaseConnect:
    def emotion_collection_find():
        return emotion_collection.find({})
    
    async def emotion_collection_find_one_id(id: ObjectId):
        return await emotion_collection.find_one({"_id":id})
    async def emotion_collection_find_one_username(username):
        return await emotion_collection.find_one({"username":username})
    
    async def emotion_collection_insert_one(doc):
        await emotion_collection.insert_one(doc)
    
    async def emotion_collection_update_one(id: ObjectId, doc):
        await emotion_collection.update_one(
            {"_id":id},
            {"$set": doc})
    async def emotion_collection_delete_one(id: ObjectId):
        await emotion_collection.delete_one({"_id":id})
        
        
    async def user_collection_insert_one(doc):
        await user_collection.insert_one(doc)
    async def user_collection_find_one_username(username):
        return await user_collection.find_one({"username":username})