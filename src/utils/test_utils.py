# from api.routers.emotions import get_current_user
# from src.api.dependencies.database import DatabaseConnect
# import pytest
# from src.main import app
# from bson.objectid import ObjectId
# from fastapi.testclient import TestClient
# from fastapi import status


# test_client = DatabaseConnect.mongo_connect()
# test_emotion_project_db=test_client["test"]
# test_emotion_collection=test_emotion_project_db["emotion_test"]

# test_user_id='a1b2c3d4e5f6000000000000'

# def override_get_current_user():
#     return {'username': 'test_user', '_id': ObjectId(test_user_id)}


# app.dependency_overrides[get_current_user]=override_get_current_user

# client=TestClient(app)

# def test_retrieve_emotions():
#     response=client.get('/api/v1/emotions/')
#     assert response.status_code==status.HTTP_200_OK
#     assert response.json()==[]