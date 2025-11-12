from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File
import os
from starlette import status
from dotenv import load_dotenv,find_dotenv
from pymongo import AsyncMongoClient
from pydantic import BaseModel
from bson.objectid import ObjectId
from google import genai
from google.genai import types
from typing import List

router=APIRouter(
    prefix='/api/v1/emotions',
    tags=['Emotions']
)

load_dotenv(find_dotenv())
password = os.environ.get("MONGO_PASS")
max_image_size = int(os.environ.get("MAX_IMAGE_SIZE"))

gemini_client = genai.Client()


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
    prompt="""The image should contain the image of a person. If the image is not of a person\
            then reply with 'Not a person' , if the image is not clear not blurry or you are not able to analyse it\
            then reply with 'Not a clear image', if the image is of a person then analyse the emotion of the person\
            in the image and only reply in python string format where the first value is emotion and the next value is emoji. example output: happy,😊\
            If emotion is Happy, then emoji is 😊.\
            If emotion is Sad, then emoji is 😢.\
            If emotion is Angry, then emoji is 😣.\
            If emotion is Surprised, then emoji is 😮.\
            If emotion is Neutral, then emoji is 😐.\
            If emotion is Fearful, then emoji is 😨.\
            If emotion is Disgusted, then emoji is 😣."""
            
    for image in images:
        image_bytes=await image.read()
        response=gemini_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type=image.content_type,
                ),
                prompt
            ]
        )
        result=response.text
        if result=='Not a person' or result=='Not a clear image':
            raise HTTPException(status_code=400,detail=f"{image.filename} is '{result}'")
        comma=result.find(',')
        emotion=result[0:comma]
        emoji=result[-1]
        
        print(emotion,emoji)
        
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
        

@router.put("/{id}")
async def update_emotion_id(id:str):
    _id=ObjectId(id)
    emotion=await emotion_collection.find_one({"_id":_id})
    if emotion is None:
        raise HTTPException(status_code=404, detail=f"The id: {id} is not present")
    
    
    
    
@router.delete("/{id}")
async def delete_emotion_id(id: str):
    _id=ObjectId(id)
    emotion=await emotion_collection.find_one({"_id":_id})
    if emotion is None:
        raise HTTPException(status_code=404,detail=f"The id: {id} is not present")
    await emotion_collection.delete_one({"_id":_id})
    return {"The emotion record with id: {id} is deleted"}