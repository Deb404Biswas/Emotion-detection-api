import pytest
from pytest_asyncio import is_async_test
import asyncio
from bson.objectid import ObjectId
from dotenv import load_dotenv, find_dotenv
from pymongo import AsyncMongoClient
import os
import pytest
from src.api.routers.emotions import get_current_user
from src.api.routers.emotions import EmotionAnalysis
from src.main import app
from httpx import AsyncClient, ASGITransport

load_dotenv(find_dotenv())
mock_user_id_str = '691878de525edb130c1c104f'

def override_current_user():
    return {'username': 'test_user', '_id': ObjectId(mock_user_id_str)}


# Mark all async tests to use session-scoped loop
def pytest_collection_modifyitems(items):
    pytest_asyncio_tests = (item for item in items if is_async_test(item))
    session_scope_marker = pytest.mark.asyncio(loop_scope="session")
    for async_test in pytest_asyncio_tests:
        async_test.add_marker(session_scope_marker, append=False)

# Session-scoped event loop
@pytest.fixture(scope="session")
def event_loop():
    policy = asyncio.get_event_loop_policy()
    loop = policy.new_event_loop()
    yield loop
    loop.close()


class TestDatabaseConnect:
    emotion_test_collection = None
    user_test_collection = None
    
    @staticmethod
    def emotion_collection_find():
        return TestDatabaseConnect.emotion_test_collection.find({})
    
    @staticmethod
    async def emotion_collection_find_one_id(id: ObjectId):
        return await TestDatabaseConnect.emotion_test_collection.find_one({"_id": id})
    
    @staticmethod
    async def emotion_collection_find_one_username(username):
        return await TestDatabaseConnect.emotion_test_collection.find_one({"username": username})
    
    @staticmethod
    async def emotion_collection_insert_one(doc):
        return await TestDatabaseConnect.emotion_test_collection.insert_one(doc)
    
    @staticmethod
    async def emotion_collection_update_one(id: ObjectId, doc):
        return await TestDatabaseConnect.emotion_test_collection.update_one(
            {"_id": id},
            {"$set": doc}
        )
    
    @staticmethod
    async def emotion_collection_delete_one(id: ObjectId):
        return await TestDatabaseConnect.emotion_test_collection.delete_one({"_id": id})
    
    @staticmethod
    async def user_collection_insert_one(doc):
        return await TestDatabaseConnect.user_test_collection.insert_one(doc)
    
    @staticmethod
    async def user_collection_find_one_username(username):
        return await TestDatabaseConnect.user_test_collection.find_one({"username": username})
    
@pytest.fixture(scope="session")
async def mongo_client():
    mongo_password = os.environ.get("MONGO_PASS")
    connection_string = f"mongodb+srv://Debdwaipayan:{mongo_password}@internship.3kcwior.mongodb.net/?tls=true&tlsAllowInvalidCertificates=true&appName=Internship"
    client = AsyncMongoClient(connection_string)
    
    db = client["test-emotions-detection"]
    TestDatabaseConnect.emotion_test_collection = db["emotions_test"]
    TestDatabaseConnect.user_test_collection = db["users_test"]
    
    yield client
    
    await client.close()

@pytest.fixture(scope="function", autouse=True)
async def cleanup_database(mongo_client):
    yield
    await TestDatabaseConnect.emotion_test_collection.delete_many({})
    await TestDatabaseConnect.user_test_collection.delete_many({})

@pytest.fixture(scope="function")
async def client(mongo_client):
    app.dependency_overrides[get_current_user] = override_current_user
    
    import src.api.routers.emotions as emotions_module
    original_db = emotions_module.DatabaseConnect
    emotions_module.DatabaseConnect = TestDatabaseConnect
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    
    emotions_module.DatabaseConnect = original_db
    app.dependency_overrides.clear()
    
@pytest.fixture(scope="function")
async def auth_client(mongo_client):
    """HTTP client for auth endpoints without authentication override"""
    import src.api.routers.auth as auth_module
    original_db = auth_module.DatabaseConnect
    auth_module.DatabaseConnect = TestDatabaseConnect
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    
    auth_module.DatabaseConnect = original_db
    app.dependency_overrides.clear()