from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, UploadFile, Depends
from starlette import status
from bson.objectid import ObjectId
from typing import List, Annotated
from src.services.emotion_service import EmotionAnalysis
from .auth import get_current_user
from src.api.dependencies.database import DatabaseConnect
from dotenv import load_dotenv,find_dotenv
import os


router=APIRouter(
    prefix='/api/v1/emotions',
    tags=['Emotions']
)


load_dotenv(find_dotenv())
max_image_size = int(os.environ.get("MAX_IMAGE_SIZE"))


current_user = Annotated[dict, Depends(get_current_user)]

@router.get("/", status_code=status.HTTP_200_OK)
async def retrieve_emotions(user: current_user):
    cursor=DatabaseConnect.emotion_collection_find()
    emotions=[]
    async for emotion in cursor:
        if user["_id"] == emotion["user_id"]:
            emotion["_id"]=str(emotion.pop("_id"))
            if "user_id" in emotion:
                emotion["user_id"]=str(emotion.pop("user_id"))
            emotions.append(emotion)
    return emotions
    
@router.get("/{id}",status_code=status.HTTP_200_OK)
async def retrieve_emotions_id(id:str,user: current_user):
    try:
        provided_id=ObjectId(id)
        emotion=await DatabaseConnect.emotion_collection_find_one_id(provided_id)
        if emotion is None:
            raise HTTPException(status_code=404,detail=f"The id: {id} is not present")
        if user["_id"] != emotion["user_id"]:
            raise HTTPException(status_code=403,detail=f"The user is not allowed to access info with id:{id}")
        emotion['_id']=str(emotion.pop('_id'))
        if 'user_id' in emotion:
            emotion['user_id']=str(emotion.pop('user_id'))
        return emotion
    except Exception as e:
        raise HTTPException(status_code=500,detail=f"Unhandled exception:{e}")
    

@router.post("/",status_code=status.HTTP_201_CREATED)
async def upload_manymimage_emotion(images:List[UploadFile],user: current_user):
    created_list={}
    for image in images:
        if image.size > max_image_size:
            raise HTTPException(status_code=400,detail=f"The image {image.filename} exceeds 10MB")
        result =await EmotionAnalysis.emotion_detection(image)
        if result=='Not a person' or result=='Not a clear image':
            raise HTTPException(status_code=400,detail=f"{image.filename} is '{result}'")
        
        comma=result.find(',')
        emotion=result[0:comma]
        emoji=result[-1]
        
        print(emotion,emoji)
        created_list[f"The person in {image.filename} has the expression"]=f"{emotion},{emoji}"

        doc = {
            "user_id": user["_id"],
            "filename":image.filename,
            "emotion":emotion,
            "emoji":emoji,
            "created_at":datetime.now(timezone.utc),
            "updated_at":datetime.now(timezone.utc),
            "metadata":{
                "image_size":image.size
            }
        }
        await DatabaseConnect.emotion_collection_insert_one(doc)
    return created_list
        

@router.put("/{id}")
async def update_emotion_id(id:str, image:UploadFile,user: current_user):
    provided_id=ObjectId(id)
    
    emotion=await DatabaseConnect.emotion_collection_find_one_id(provided_id)
    if emotion is None:
        raise HTTPException(status_code=404, detail=f"The id: {id} is not present")
    
    if user["_id"]!=emotion["user_id"]:
        raise HTTPException(status_code=403,detail=f"The user is not allowed to update the info in emotions id:{id}")
    
    if image.size > max_image_size:
        raise HTTPException(status_code=400,detail=f"The image {image.filename} exceeds 10MB")
    
    result=await EmotionAnalysis.emotion_detection(image)
    
    if result=='Not a person' or result=='Not a clear image':
        raise HTTPException(status_code=400,detail=f"{image.filename} is '{result}'")
    comma=result.find(',')
    emotion=result[0:comma]
    emoji=result[-1]
        
    doc={
        "emotion":emotion,
        "filename":image.filename,
        "emoji": emoji,
        "updated_at": datetime.now(timezone.utc),
        "metadata":{
            "image_size": image.size
        }
    }
    
    await DatabaseConnect.emotion_collection_update_one(provided_id,doc)
    
    return {f"The new updated record is as follows:{doc}"}
    
    
@router.delete("/{id}")
async def delete_emotion_id(id: str,user: current_user):
    provided_id=ObjectId(id)
    emotion=await DatabaseConnect.emotion_collection_find_one_id(provided_id)
    if emotion is None:
        raise HTTPException(status_code=404,detail=f"The id: {id} is not present")
    if user["_id"]!=emotion["user_id"]:
        raise HTTPException(status_code=403,detail=f"The user is not allowed to delete the info in emotions id:{id}")
    await DatabaseConnect.emotion_collection_delete_one(provided_id)
    return {f"The emotion record with id: {id} is deleted"}