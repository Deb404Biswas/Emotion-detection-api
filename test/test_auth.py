from test.conftest import TestDatabaseConnect
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=['argon2'], deprecated='auto')

async def test_register_new_user_success(auth_client):
    user_data = {
        "username": "newuser",
        "password": "newuser123"
    }
    response = await auth_client.post("/auth/register", json=user_data)
    assert response.status_code==201
    res_data = response.json()
    assert "New user with username: newuser added to database" in str(res_data)
    
async def test_register_new_user_fail_user_auth(auth_client):
    user_data = {
        "username": "testuser",
        "password": "testuser123"
    }
    existing_user={
        "username": "testuser",
        "password": "testuser"
    }
    await TestDatabaseConnect.user_collection_insert_one(existing_user)
    response = await auth_client.post("/auth/register", json=user_data)
    assert response.status_code == 400
    
async def test_login_with_accessToken_pass(auth_client):
    password='test123'
    user_data={
        'username':'testuser',
        'password':password
    }
    existing_data={
        'username':'testuser',
        'hashed_password': pwd_context.hash(password)
    }
    await TestDatabaseConnect.user_collection_insert_one(existing_data)
    response = await auth_client.post("/auth/token", data=user_data)
    assert response.status_code==200
    res_data=response.json()
    assert res_data['token_type']=='bearer'
    
async def test_login_with_accessToken_user_auth_username_fail(auth_client):
    password='test123'
    user_data={
        'username':'test_user123',
        'password':password
    }
    existing_user={
        'username':'testuser',
        'hashed_password':pwd_context.hash(password)
    }
    await TestDatabaseConnect.user_collection_insert_one(existing_user)
    response = await auth_client.post("/auth/token", data=user_data)
    assert response.status_code==404
    res_data=response.json()
    assert res_data['detail']=='test_user123 not found'

async def test_login_with_accessToken_user_auth_password_fail(auth_client):
    password='test123'
    user_data={
        'username':'testuser',
        'password': 'test_user_123456'
    }
    existing_user={
        'username':'testuser',
        'hashed_password':pwd_context.hash(password)
    }
    await TestDatabaseConnect.user_collection_insert_one(existing_user)
    response = await auth_client.post("/auth/token", data=user_data)
    assert response.status_code==401
    res_data=response.json()
    assert res_data['detail']=='Unauthorised User'