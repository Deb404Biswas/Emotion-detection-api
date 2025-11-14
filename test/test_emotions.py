# import pytest
# import httpx
# from unittest.mock import MagicMock,patch,AsyncMock
# from src.main import app
# from bson.objectid import ObjectId
# from datetime import datetime,timezone

# MOCK_USER_ID_STR = "a1b2c3d4e5f6000000000000"

# MOCK_FILE = ("test_image.jpg", b"fake image data", "image/jpeg")
# MOCK_FILE_TOO_LARGE = ("large_image.png", b"a" * 10485761, "image/png") 
# MOCK_ID = "60c5a0c30a0d4b001f8e4a99" 

# SAMPLE_DB_DOC = {
#     "_id": ObjectId(MOCK_ID),
#     "user_id":  ObjectId(MOCK_USER_ID_STR),
#     "filename": "db_image.png",
#     "emotion": "Neutral",
#     "emoji": "😐",
#     "created_at": datetime.now(timezone.utc),
#     "updated_at": datetime.now(timezone.utc),
#     "metadata": {"image_size": 12345}
# }
# SAMPLE_RESPONSE_DOC = {
#     "_id": MOCK_ID,
#     "user_id":MOCK_USER_ID_STR ,
#     "filename": "db_image.png",
#     "emotion": "Neutral",
#     "emoji": "😐",
#     "created_at": SAMPLE_DB_DOC["created_at"].isoformat().replace('+00:00', 'Z'),
#     "updated_at": SAMPLE_DB_DOC["updated_at"].isoformat().replace('+00:00', 'Z'),
#     "metadata": {"image_size": 12345}
# }


# @pytest.fixture
# def mock_emotion_anaysis():
#     with patch("src.api.routers.emotions.EmotionAnalysis.emotion_detection",\
#         new_callable=AsyncMock) as mock_detection:
#         yield mock_detection
        
# @pytest.fixture
# def mock_db_connection():
#     with patch("src.api.routers.emotions.DatabaseConnect.mongo_connect",\
#         new_callable=MagicMock) as mock_connection:
#         yield mock_connection
        
# @pytest.fixture
# def mock_db_collection():
#     with patch("src.api.routers.emotions.emotion_collection",\
#         new_callable=AsyncMock) as mock_collection:
#         mock_collection.find_one = AsyncMock(return_value=SAMPLE_DB_DOC)
#         mock_collection.insert_one = AsyncMock()
#         mock_collection.update_one = AsyncMock()
#         mock_collection.delete_one = AsyncMock()
#         yield mock_collection
              
# @pytest.fixture
# def mock_get_current_user():
#     def user_dependency():
#         return {'username': 'test_user', '_id': ObjectId(MOCK_USER_ID_STR)}
#     with patch("src.api.routers.emotions.get_current_user",new_callable=user_dependency):
#         yield
        
# @pytest.fixture
# def mock_current_user(mock_get_current_user):
#     with patch("src.api.routers.emotions.current_user", new_callable=mock_get_current_user):
#         yield
        
# @pytest.fixture(autouse=True)
# def mock_env_vars():
#     with patch.dict("os.environ",{"MAX_IMAGE_SIZE":"10485760"}):
#         from src.main import app as application
#         yield application

# @pytest.fixture
# async def async_client(mock_current_user,mock_env_vars):
#     app=mock_env_vars
#     async with httpx.AsyncClient(
#         transport=httpx.ASGITransport(app=app),
#         base_url="http://test") as client:
#         yield client



# @pytest.mark.asyncio
# async def test_retrieve_emotions_id(async_client,mock_db_collection):
#     response = await async_client.get(f"/api/v1/emotions/{MOCK_ID}")
#     assert response.status_code==200
#     assert response.json()==SAMPLE_RESPONSE_DOC
    