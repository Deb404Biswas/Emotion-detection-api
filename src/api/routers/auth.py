from fastapi import APIRouter,HTTPException,Depends
from starlette import status
from pydantic import BaseModel
from dotenv import load_dotenv,find_dotenv
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from typing import Annotated
from datetime import timedelta, datetime
from bson.objectid import ObjectId
from src.api.dependencies.database import DatabaseConnect
from src.api.dependencies.auth import JWT_logic

router=APIRouter(
    prefix="/auth",
    tags=['Auth']
)

pwd_context = CryptContext(schemes=['argon2'], deprecated='auto')
oauth2_bearer = OAuth2PasswordBearer(tokenUrl='auth/token')

load_dotenv(find_dotenv())

client = DatabaseConnect.mongo_connect()

emotion_project_db=client["emotions-detection"]
emotion_collection=emotion_project_db["emotions"]
user_collection=emotion_project_db["users"]

class Token(BaseModel):
    access_token: str
    token_type: str
    
class UserRequest(BaseModel):
    username: str
    password: str
    
async def user_authentication(username,password):
    user = await user_collection.find_one({"username": username})
    if user is None:
        raise HTTPException(status_code=404,detail=f"{username} not found")
    if not pwd_context.verify(password,user["hashed_password"]):
        raise HTTPException(status_code=401,detail="Unauthorised User")
    return user

def create_access_token(form_username:str ,id: ObjectId,expires_delta: timedelta):
    return JWT_logic.jwt_encode(form_username,id,expires_delta)

async def get_current_user(token : Annotated[str, Depends(oauth2_bearer)]):
    return await JWT_logic.jwt_authorisation(token)
    
@router.post("/register",status_code=status.HTTP_201_CREATED)
async def create_new_user(user_req: UserRequest):
    if await user_collection.find_one({"username":user_req.username}) is not None:
        raise HTTPException(status_code=400,detail=f"{user_req.username} already exists.")
    doc={
        "username":user_req.username,
        "hashed_password": pwd_context.hash(user_req.password),
        "created_at": datetime.now()
    }
    await user_collection.insert_one(doc)
    return {f"New user with username: {user_req.username} added to database. Remember your password!"}

@router.post("/token",response_model=Token)
async def login_with_accessToken(form_data : Annotated[OAuth2PasswordRequestForm,Depends()]):
    user=await user_authentication(form_data.username, form_data.password)
    token=create_access_token(user["username"],user["_id"],timedelta(minutes=20))
    return {'access_token': token, 'token_type': 'bearer'}