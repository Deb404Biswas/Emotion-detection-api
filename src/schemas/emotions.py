from datetime import datetime
from bson.objectid import ObjectId
from pydantic import Field
{
    "_id": ObjectId,
    "user_id": ObjectId,
    "filename":str,
    "emotion":str,
    "emoji":str,
    "created_at":datetime,
    "updated_at":datetime,
    "metadata":dict
}