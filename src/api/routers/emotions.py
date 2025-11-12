from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File
import os
from starlette import status
from dotenv import load_dotenv,find_dotenv
from pymongo import AsyncMongoClient
from pydantic import BaseModel
from bson.objectid import ObjectId
from typing import List
from services.emotion_service import ImageAnalysis

router=APIRouter(
    prefix='/api/v1/emotions',
    tags=['Emotions']
)


load_dotenv(find_dotenv())
password = os.environ.get("MONGO_PASS")
max_image_size = int(os.environ.get("MAX_IMAGE_SIZE"))




connection_string = f"mongodb+srv://Debdwaipayan:{password}@internship.3kcwior.mongodb.net/?tls=true&tlsAllowInvalidCertificates=true&appName=Internship"
client = AsyncMongoClient(connection_string)

emotion_project_db=client["emotions-detection"]
emotion_collection=emotion_project_db["emotions"]
user_collection=emotion_project_db["users"]


@router.get("/", status_code=status.HTTP_200_OK)
async def retrieve_emotions():
    cursor=emotion_collection.find({})
    emotions=[]
    async for emotion in cursor:
        emotion["_id"]=str(emotion.pop("_id"))
        if "user_id" in emotion:
            emotion["user_id"]=str(emotion.pop("user_id"))
        emotions.append(emotion)
    return emotions
    
@router.get("/{id}",status_code=status.HTTP_200_OK)
async def retrieve_emotions_id(id:str):
    _id=ObjectId(id)
    emotion=await emotion_collection.find_one({"_id":_id})
    if emotion is None:
        raise HTTPException(status_code=404,detail=f"The id: {id} is not present")
    emotion['_id']=str(emotion.pop('_id'))
    if 'user_id' in emotion:
        emotion['user_id']=str(emotion.pop('user_id'))
    return emotion

@router.post("/",status_code=status.HTTP_201_CREATED)
async def upload_manymimage_emotion(images:List[UploadFile]):
    created_list={}
    for image in images:
        result =await ImageAnalysis.emotion_detection(image)
        if result=='Not a person' or result=='Not a clear image':
            raise HTTPException(status_code=400,detail=f"{image.filename} is '{result}'")
        
        comma=result.find(',')
        emotion=result[0:comma]
        emoji=result[-1]
        
        print(emotion,emoji)
        created_list[f"The person in {image.filename} has the expression"]=f"{emotion},{emoji}"
        user_id=ObjectId('690dcd08873f8d399560c799')
        doc = {
            "user_id": user_id,
            "filename":image.filename,
            "emotion":emotion,
            "emoji":emoji,
            "created_at":datetime.now(),
            "updated_at":datetime.now(),
            "metadata":{
                "image_size":image.size
            }
        }
        await emotion_collection.insert_one(doc)
    return created_list
        

@router.put("/{id}")
async def update_emotion_id(id:str, image:UploadFile):
    _id=ObjectId(id)
    emotion=await emotion_collection.find_one({"_id":_id})
    if emotion is None:
        raise HTTPException(status_code=404, detail=f"The id: {id} is not present")
    result=await ImageAnalysis.emotion_detection(image)
    if result=='Not a person' or result=='Not a clear image':
        raise HTTPException(status_code=400,detail=f"{image.filename} is '{result}'")
    comma=result.find(',')
    emotion=result[0:comma]
    emoji=result[-1]
    
    doc={
        "emotion":emotion,
        "filename":image.filename,
        "emoji": emoji,
        "created_at": datetime.now(),
        "metadata":{
            "image_size": image.size
        }
    }
    
    await emotion_collection.update_one(
        {"_id":id},
        {"$set": doc}
    )
    
    return {f"The new updated record is as follows:\n{doc}"}
    
    
@router.delete("/{id}")
async def delete_emotion_id(id: str):
    _id=ObjectId(id)
    emotion=await emotion_collection.find_one({"_id":_id})
    if emotion is None:
        raise HTTPException(status_code=404,detail=f"The id: {id} is not present")
    await emotion_collection.delete_one({"_id":_id})
    return {"The emotion record with id: {id} is deleted"}