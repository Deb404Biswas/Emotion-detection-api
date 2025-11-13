 # JWT authentication logic
from dotenv import load_dotenv,find_dotenv
from jose import jwt
import os
from bson.objectid import ObjectId
from datetime import timedelta, datetime, timezone
from jose import jwt,JWTError
from fastapi import HTTPException
from starlette import status

try: 
    load_dotenv(find_dotenv())
    ALGORITHM=os.environ.get("JWT_ALGORITHM")
    SECRET_KEY=os.environ.get("JWT_SECRET_KEY")
except Exception as e:
    raise HTTPException(status_code=500,detail=f"Error: {e}")

class JWT_logic:
    async def jwt_authorisation(token):
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            username: str = payload.get('sub')
            user_id: str = payload.get('id')
            if username is None or user_id is None:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                    detail='Could not validate user.')
            return {'username': username, '_id': ObjectId(user_id)}
        except JWTError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail='Could not validate user.')
    
    def jwt_encode(form_username:str ,id: ObjectId,expires_delta: timedelta):
        try:
            encode = {'sub': form_username, 'id' : str(id)}
            expires = datetime.now(timezone.utc) + expires_delta
            encode.update({'exp': expires})
            return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)
        except JWTError:
            raise HTTPException(status_code=500,detail="Server error while authentication encoding")