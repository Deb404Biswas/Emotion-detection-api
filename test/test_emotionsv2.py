from src.api.routers.emotions import get_current_user
from src.api.dependencies.database import DatabaseConnect
import pytest
from src.main import app
from bson.objectid import ObjectId
from fastapi import status
from datetime import datetime, timezone
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from httpx import AsyncClient, ASGITransport


test_client: AsyncIOMotorClient = DatabaseConnect.mongo_connect()
test_emotion_project_db = test_client["test"]
test_emotion_collection = test_emotion_project_db["emotion_test"]

test_user_id = 'a1b2c3d4e5f6000000000000'

def override_get_current_user():
    return {'username': 'test_user', '_id': ObjectId(test_user_id)}

app.dependency_overrides[get_current_user] = override_get_current_user

client = AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


MOCK_ID = "60c5a0c30a0d4b001f8e4a99"
MOCK_USER_ID_STR = "a1b2c3d4e5f6000000000000"

SAMPLE_DB_DOC = {
    "_id": ObjectId(MOCK_ID),
    "user_id": ObjectId(MOCK_USER_ID_STR),
    "filename": "db_image.png",
    "emotion": "Neutral",
    "emoji": "😐",
    "created_at": datetime.now(timezone.utc),
    "updated_at": datetime.now(timezone.utc),
    "metadata": {"image_size": 12345}
}

SAMPLE_RESPONSE_DOC = {
    '_id': MOCK_ID,
    'user_id': MOCK_USER_ID_STR,
    'filename': "db_image.png",
    'emotion': "Neutral",
    'emoji': "😐",
    'created_at': SAMPLE_DB_DOC["created_at"].isoformat().replace('+00:00', 'Z'),
    'updated_at': SAMPLE_DB_DOC["updated_at"].isoformat().replace('+00:00', 'Z'),
    'metadata': {"image_size": 12345}
}

@pytest.fixture
async def setup_teardown_emotion():
    await test_emotion_collection.insert_one(SAMPLE_DB_DOC)
    yield
    await test_emotion_collection.delete_many({})

@pytest.mark.asyncio
async def test_retrieve_emotions(setup_teardown_emotion):
    response = await client.get('/api/v1/emotions/')
    assert response.status_code == status.HTTP_200_OK
    assert response.json()==SAMPLE_RESPONSE_DOC

@pytest.mark.asyncio
async def test_retrieve_emotions_id_failed(setup_teardown_emotion):
    response = await client.get('/api/v1/emotions/1')
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()=={"The id is not present"}
    
@pytest.mark.asyncio
async def test_retrieve_emotions_id_passed(setup_teardown_emotion):
    response = await client.get(f'/api/v1/emotions/{MOCK_ID}')
    assert response.status_code == status.HTTP_200_OK
    assert response.json()==SAMPLE_RESPONSE_DOC