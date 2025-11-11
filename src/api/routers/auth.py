from fastapi import APIRouter,HTTPException,Depends
import os
from starlette import status
from pydantic import BaseModel
from dotenv import load_dotenv,find_dotenv
from pymongo import AsyncMongoClient
from jose import jwt,JWTError
from passlib.context import CryptContext
import datetime
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from typing import Annotated
from datetime import timedelta, datetime, timezone
from bson.objectid import ObjectId

router=APIRouter(
    prefix="/auth",
    tags=['Auth']
)

bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
oauth2_bearer = OAuth2PasswordBearer(tokenUrl='auth/token')

load_dotenv(find_dotenv())
mongo_password = os.environ.get("MONGO_PASS")

connection_string = f"mongodb+srv://Debdwaipayan:{mongo_password}@internship.3kcwior.mongodb.net/?tls=true&tlsAllowInvalidCertificates=true&appName=Internship"
client = AsyncMongoClient(connection_string)

emotion_project_db=client["emotions-detection"]
emotion_collection=emotion_project_db["emotions"]
user_collection=emotion_project_db["users"]

ALGORITHM=os.environ.get("JWT_ALGORITHM")
SECRET_KEY=os.environ.get("JWT_SECRET_KEY")

class Token(BaseModel):
    access_token: str
    token_type: str
    
class UserRequest(BaseModel):
    username: str
    password: str

def user_authentication(username,password):
    user = user_collection.find_one({"username": username})
    if user is None:
        raise HTTPException(status_code=404,detail=f"{username} not found")
    if not bcrypt_context.verify(password,user.hashed_password):
        raise HTTPException(status_code=401,detail="Unauthorised User")
    return True

def create_access_token(form_username:str ,id: ObjectId,expires_delta: timedelta):
    encode = {'sub': form_username, 'id' : id}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({'exp': expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token : Annotated[str, Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get('sub')
        user_id: ObjectId = payload.get('id')
        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                detail='Could not validate user.')
        return {'username': username, '_id': user_id}
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail='Could not validate user.')
    
    
@router.post("/register",status_code=status.HTTP_201_CREATED)
async def create_new_user(user_req: UserRequest):
    if await user_collection.find_one({"username":user_req.username}) is not None:
        raise HTTPException(status_code=400,detail=f"{user_req.username} already exists.")
    doc={
        "username":user_req.username,
        "hashed_password": bcrypt_context.hash(user_req.password),
        "created_at": datetime.now()
    }
    await user_collection.insert_one(doc)
    return {f"New user with username: {user_req.username} added to database. Remember your password!"}

@router.post("/token",response_model=Token)
async def login_with_accessToken(form_data : Annotated[OAuth2PasswordRequestForm,Depends()]):
    user=await user_authentication(form_data.username, form_data.password)
    if user is False:
        return HTTPException(status_code=401, detail="Cannot authorise user")
    user_indb=user_collection.find_one({"username":form_data.username})
    token=create_access_token(form_data.username,user_indb["_id"],timedelta(minutes=20))
    
    return {'access_token': token, 'token_type': 'bearer'}