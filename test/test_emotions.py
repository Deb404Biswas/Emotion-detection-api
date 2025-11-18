# """
# test_emotions.py

# Pytest file for testing emotion API endpoints in emotions.py
# """

# import pytest
# from fastapi import FastAPI
# from fastapi.testclient import TestClient
# from src.api.routers.emotions import get_current_user
# from unittest.mock import AsyncMock, MagicMock, patch
# from bson.objectid import ObjectId
# from datetime import datetime, timezone
# from io import BytesIO

# # Import your router
# from src.api.routers.emotions import router

# # Create a FastAPI app instance for testing
# app = FastAPI()
# app.include_router(router)
# def get_test_user():
#     return {'username': 'test_user', '_id': ObjectId('507f1f77bcf86cd799439011')}
# app.dependency_overrides[get_current_user]=get_test_user
# # Fixtures
# @pytest.fixture
# def mock_user():
#     """Mock authenticated user"""
#     return {
#         "_id": ObjectId("507f1f77bcf86cd799439011"),
#         "username": "testuser",
#         "email": "test@example.com"
#     }


# @pytest.fixture
# def mock_emotion_doc():
#     """Mock emotion document from database"""
#     return {
#         "_id": ObjectId("507f1f77bcf86cd799439012"),
#         "user_id": ObjectId("507f1f77bcf86cd799439011"),
#         "filename": "test_image.jpg",
#         "emotion": "happy",
#         "emoji": "😊",
#         "created_at": datetime.now(timezone.utc),
#         "updated_at": datetime.now(timezone.utc),
#         "metadata": {
#             "image_size": 5000
#         }
#     }


# @pytest.fixture
# def client():
#     """Create test client"""
#     return TestClient(app)


# @pytest.fixture
# def mock_image_file():
#     """Create mock image file for upload"""
#     file_content = b"fake image content"
#     file = BytesIO(file_content)
#     return {
#         "filename": "test_image.jpg",
#         "file": file,
#         "size": len(file_content),
#         "content_type": "image/jpeg"
#     }


# # Test GET /api/v1/emotions/ - Retrieve all emotions
# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.DatabaseConnect.emotion_collection_find")
# def test_retrieve_emotions_success(mock_db_find, mock_auth, client, mock_user, mock_emotion_doc):
#     """Test retrieving all emotions for authenticated user"""
#     # Setup mocks
#     mock_auth.return_value = mock_user
    
#     # Mock async cursor
#     async def mock_cursor():
#         yield mock_emotion_doc
    
#     mock_db_find.return_value = mock_cursor()
    
#     # Make request
#     response = client.get("/api/v1/emotions/")
    
#     # Assertions
#     assert response.status_code == 200
#     emotions = response.json()
#     assert isinstance(emotions, list)
#     assert len(emotions) > 0


# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.DatabaseConnect.emotion_collection_find")
# def test_retrieve_emotions_empty(mock_db_find, mock_auth, client, mock_user):
#     """Test retrieving emotions when no data exists"""
#     mock_auth.return_value = mock_user
    
#     async def mock_cursor():
#         return
#         yield  # Empty generator
    
#     mock_db_find.return_value = mock_cursor()
    
#     response = client.get("/api/v1/emotions/")
    
#     assert response.status_code == 200
#     assert response.json() == []


# # Test GET /api/v1/emotions/{id} - Retrieve emotion by ID
# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.DatabaseConnect.emotion_collection_find_one_id")
# def test_retrieve_emotion_by_id_success(mock_db_find_one, mock_auth, client, mock_user, mock_emotion_doc):
#     """Test retrieving a specific emotion by valid ID"""
#     mock_auth.return_value = mock_user
#     mock_db_find_one.return_value = mock_emotion_doc
    
#     emotion_id = str(mock_emotion_doc["_id"])
#     response = client.get(f"/api/v1/emotions/{emotion_id}")
    
#     assert response.status_code == 200
#     emotion = response.json()
#     assert emotion["filename"] == "test_image.jpg"
#     assert emotion["emotion"] == "happy"


# @patch("src.api.routers.emotions.get_current_user")
# def test_retrieve_emotion_invalid_id_format(mock_auth, client, mock_user):
#     """Test retrieving emotion with invalid ObjectId format"""
#     mock_auth.return_value = mock_user
    
#     response = client.get("/api/v1/emotions/invalid_id_format")
    
#     assert response.status_code == 400
#     assert "not a valid ObjectId format" in response.json()["detail"]


# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.DatabaseConnect.emotion_collection_find_one_id")
# def test_retrieve_emotion_not_found(mock_db_find_one, mock_auth, client, mock_user):
#     """Test retrieving emotion that doesn't exist"""
#     mock_auth.return_value = mock_user
#     mock_db_find_one.return_value = None
    
#     valid_id = str(ObjectId())
#     response = client.get(f"/api/v1/emotions/{valid_id}")
    
#     assert response.status_code == 404
#     assert "not present" in response.json()["detail"]


# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.DatabaseConnect.emotion_collection_find_one_id")
# def test_retrieve_emotion_forbidden(mock_db_find_one, mock_auth, client, mock_user, mock_emotion_doc):
#     """Test retrieving emotion belonging to another user"""
#     mock_auth.return_value = mock_user
    
#     # Create emotion doc with different user_id
#     other_user_doc = mock_emotion_doc.copy()
#     other_user_doc["user_id"] = ObjectId("507f1f77bcf86cd799439099")
#     mock_db_find_one.return_value = other_user_doc
    
#     emotion_id = str(other_user_doc["_id"])
#     response = client.get(f"/api/v1/emotions/{emotion_id}")
    
#     assert response.status_code == 403
#     assert "not allowed to access" in response.json()["detail"]


# # Test POST /api/v1/emotions/ - Upload images for emotion detection
# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.EmotionAnalysis.emotion_detection")
# @patch("src.api.routers.emotions.DatabaseConnect.emotion_collection_insert_one")
# def test_upload_image_success(mock_db_insert, mock_emotion_service, mock_auth, client, mock_user):
#     """Test successful image upload and emotion detection"""
#     mock_auth.return_value = mock_user
#     mock_emotion_service.return_value = "happy,😊"
#     mock_db_insert.return_value = None
    
#     # Create mock file
#     file_content = b"fake image content"
#     files = {"images": ("test.jpg", BytesIO(file_content), "image/jpeg")}
    
#     response = client.post("/api/v1/emotions/", files=files)
    
#     assert response.status_code == 201
#     result = response.json()
#     assert "The person in test.jpg has the expression" in str(result)


# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.EmotionAnalysis.emotion_detection")
# def test_upload_image_not_person(mock_emotion_service, mock_auth, client, mock_user):
#     """Test upload when image is not a person"""
#     mock_auth.return_value = mock_user
#     mock_emotion_service.return_value = "Not a person"
    
#     file_content = b"fake image content"
#     files = {"images": ("test.jpg", BytesIO(file_content), "image/jpeg")}
    
#     response = client.post("/api/v1/emotions/", files=files)
    
#     assert response.status_code == 400
#     assert "Not a person" in response.json()["detail"]


# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.EmotionAnalysis.emotion_detection")
# def test_upload_image_not_clear(mock_emotion_service, mock_auth, client, mock_user):
#     """Test upload when image is not clear"""
#     mock_auth.return_value = mock_user
#     mock_emotion_service.return_value = "Not a clear image"
    
#     file_content = b"fake image content"
#     files = {"images": ("test.jpg", BytesIO(file_content), "image/jpeg")}
    
#     response = client.post("/api/v1/emotions/", files=files)
    
#     assert response.status_code == 400
#     assert "Not a clear image" in response.json()["detail"]


# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.max_image_size", 1000)
# def test_upload_image_exceeds_size(mock_auth, client, mock_user):
#     """Test upload when image exceeds maximum size"""
#     mock_auth.return_value = mock_user
    
#     # Create file larger than max_image_size
#     file_content = b"x" * 2000
#     files = {"images": ("large.jpg", BytesIO(file_content), "image/jpeg")}
    
#     response = client.post("/api/v1/emotions/", files=files)
    
#     assert response.status_code == 400
#     assert "exceeds 10MB" in response.json()["detail"]


# # Test PUT /api/v1/emotions/{id} - Update emotion by ID
# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.DatabaseConnect.emotion_collection_find_one_id")
# @patch("src.api.routers.emotions.EmotionAnalysis.emotion_detection")
# @patch("src.api.routers.emotions.DatabaseConnect.emotion_collection_update_one")
# def test_update_emotion_success(mock_db_update, mock_emotion_service, mock_db_find, mock_auth, client, mock_user, mock_emotion_doc):
#     """Test successful emotion update"""
#     mock_auth.return_value = mock_user
#     mock_db_find.return_value = mock_emotion_doc
#     mock_emotion_service.return_value = "sad,😢"
#     mock_db_update.return_value = None
    
#     emotion_id = str(mock_emotion_doc["_id"])
#     file_content = b"fake updated image"
#     files = {"image": ("updated.jpg", BytesIO(file_content), "image/jpeg")}
    
#     response = client.put(f"/api/v1/emotions/{emotion_id}", files=files)
    
#     assert response.status_code == 200


# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.DatabaseConnect.emotion_collection_find_one_id")
# def test_update_emotion_not_found(mock_db_find, mock_auth, client, mock_user):
#     """Test updating non-existent emotion"""
#     mock_auth.return_value = mock_user
#     mock_db_find.return_value = None
    
#     valid_id = str(ObjectId())
#     file_content = b"fake image"
#     files = {"image": ("test.jpg", BytesIO(file_content), "image/jpeg")}
    
#     response = client.put(f"/api/v1/emotions/{valid_id}", files=files)
    
#     assert response.status_code == 404


# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.DatabaseConnect.emotion_collection_find_one_id")
# def test_update_emotion_forbidden(mock_db_find, mock_auth, client, mock_user, mock_emotion_doc):
#     """Test updating emotion belonging to another user"""
#     mock_auth.return_value = mock_user
    
#     # Different user's emotion
#     other_user_doc = mock_emotion_doc.copy()
#     other_user_doc["user_id"] = ObjectId("507f1f77bcf86cd799439099")
#     mock_db_find.return_value = other_user_doc
    
#     emotion_id = str(other_user_doc["_id"])
#     file_content = b"fake image"
#     files = {"image": ("test.jpg", BytesIO(file_content), "image/jpeg")}
    
#     response = client.put(f"/api/v1/emotions/{emotion_id}", files=files)
    
#     assert response.status_code == 403


# # Test DELETE /api/v1/emotions/{id} - Delete emotion by ID
# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.DatabaseConnect.emotion_collection_find_one_id")
# @patch("src.api.routers.emotions.DatabaseConnect.emotion_collection_delete_one")
# def test_delete_emotion_success(mock_db_delete, mock_db_find, mock_auth, client, mock_user, mock_emotion_doc):
#     """Test successful emotion deletion"""
#     mock_auth.return_value = mock_user
#     mock_db_find.return_value = mock_emotion_doc
#     mock_db_delete.return_value = None
    
#     emotion_id = str(mock_emotion_doc["_id"])
#     response = client.delete(f"/api/v1/emotions/{emotion_id}")
    
#     assert response.status_code == 200
#     assert "deleted" in response.json()[f"The emotion record with id: {emotion_id} is deleted"]


# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.DatabaseConnect.emotion_collection_find_one_id")
# def test_delete_emotion_not_found(mock_db_find, mock_auth, client, mock_user):
#     """Test deleting non-existent emotion"""
#     mock_auth.return_value = mock_user
#     mock_db_find.return_value = None
    
#     valid_id = str(ObjectId())
#     response = client.delete(f"/api/v1/emotions/{valid_id}")
    
#     assert response.status_code == 404


# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.DatabaseConnect.emotion_collection_find_one_id")
# def test_delete_emotion_forbidden(mock_db_find, mock_auth, client, mock_user, mock_emotion_doc):
#     """Test deleting emotion belonging to another user"""
#     mock_auth.return_value = mock_user
    
#     # Different user's emotion
#     other_user_doc = mock_emotion_doc.copy()
#     other_user_doc["user_id"] = ObjectId("507f1f77bcf86cd799439099")
#     mock_db_find.return_value = other_user_doc
    
#     emotion_id = str(other_user_doc["_id"])
#     response = client.delete(f"/api/v1/emotions/{emotion_id}")
    
#     assert response.status_code == 403
#     assert "not allowed to delete" in response.json()["detail"]


# # Test multiple image upload
# @patch("src.api.routers.emotions.get_current_user")
# @patch("src.api.routers.emotions.EmotionAnalysis.emotion_detection")
# @patch("src.api.routers.emotions.DatabaseConnect.emotion_collection_insert_one")
# def test_upload_multiple_images(mock_db_insert, mock_emotion_service, mock_auth, client, mock_user):
#     """Test uploading multiple images at once"""
#     mock_auth.return_value = mock_user
#     mock_emotion_service.side_effect = ["happy,😊", "sad,😢", "angry,😠"]
#     mock_db_insert.return_value = None
    
#     files = [
#         ("images", ("test1.jpg", BytesIO(b"image1"), "image/jpeg")),
#         ("images", ("test2.jpg", BytesIO(b"image2"), "image/jpeg")),
#         ("images", ("test3.jpg", BytesIO(b"image3"), "image/jpeg"))
#     ]
    
#     response = client.post("/api/v1/emotions/", files=files)
    
#     assert response.status_code == 201
#     result = response.json()
#     assert len(result) == 3
