from datetime import datetime
from bson.objectid import ObjectId
from pydantic import Field
{
    "_id":ObjectId,
    "username":str,
    "hashed_password":str,
    "created_at":datetime
}