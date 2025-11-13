# MongoDB connection
from dotenv import load_dotenv,find_dotenv
from pymongo import AsyncMongoClient
import os
from fastapi import HTTPException

try:
    load_dotenv(find_dotenv())
    mongo_password = os.environ.get("MONGO_PASS")
except Exception as e:
    raise HTTPException(status_code=500,detail=f"Error:{e}")
class DatabaseConnect:
    def mongo_connect():
        try:
            connection_string = f"mongodb+srv://Debdwaipayan:{mongo_password}@internship.3kcwior.mongodb.net/?tls=true&tlsAllowInvalidCertificates=true&appName=Internship"
            client = AsyncMongoClient(connection_string)
            return client
        except:
            raise HTTPException(status_code=500,detail="MongoDB connection error")