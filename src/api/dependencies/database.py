# MongoDB connection
from dotenv import load_dotenv,find_dotenv
from pymongo import AsyncMongoClient
import os
class DatabaseConnect:
    def mongo_connect():
        load_dotenv(find_dotenv())
        mongo_password = os.environ.get("MONGO_PASS")
        connection_string = f"mongodb+srv://Debdwaipayan:{mongo_password}@internship.3kcwior.mongodb.net/?tls=true&tlsAllowInvalidCertificates=true&appName=Internship"
        client = AsyncMongoClient(connection_string)
        return client