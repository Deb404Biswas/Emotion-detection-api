from bson.objectid import ObjectId
from unittest.mock import patch
from test.conftest import TestDatabaseConnect

mock_user_id_str = '691878de525edb130c1c104f'
    
async def test_retrieve_emotions(client):
    response = await client.get("/api/v1/emotions/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

async def test_retrieve_emotion_by_id_pass(client):
    test_id = ObjectId()
    await TestDatabaseConnect.emotion_test_collection.insert_one({
        "_id": test_id,
        "user_id": ObjectId(mock_user_id_str),
        "emotion": "happy",
        "emoji": "😊"
    })
    
    response = await client.get(f"/api/v1/emotions/{str(test_id)}")
    assert response.status_code == 200
    data = response.json()
    assert data["emotion"] == "happy"
    
async def test_retrieve_emotion_by_id_notfound(client):
    test_id = ObjectId()
    notpresent_id=ObjectId()
    await TestDatabaseConnect.emotion_test_collection.insert_one({
        "_id": test_id,
        "user_id": ObjectId(mock_user_id_str),
        "emotion": "happy",
        "emoji": "😊"
    })
    response = await client.get(f"/api/v1/emotions/{str(notpresent_id)}")
    assert response.status_code==404
    
async def test_retrieve_emotion_by_id_invaliduser(client):
    test_id = ObjectId()
    wrong_user_id=ObjectId()
    await TestDatabaseConnect.emotion_test_collection.insert_one({
        "_id": test_id,
        "user_id": ObjectId(wrong_user_id),
        "emotion": "happy",
        "emoji": "😊"
    })
    response = await client.get(f"/api/v1/emotions/{str(test_id)}")
    assert response.status_code==403
    
@patch("src.api.routers.emotions.EmotionAnalysis.emotion_detection")
async def test_upload_manymimage_emotion_single_pass(mock_emotion_service,client):
    mock_emotion_service.return_value = "happy,😊"
    test_image1=b"fake_image"
    files = {"images": ("test_image.jpg", test_image1, "image/jpeg")}
    response = await client.post("/api/v1/emotions/",files=files)
    assert response.status_code == 201
    res_data= response.json()
    assert f"The person in test_image.jpg has the expression" in res_data

@patch("src.api.routers.emotions.EmotionAnalysis.emotion_detection")  
async def test_upload_manymimage_emotion_mulltiple_pass(mock_emotion_service,client):
    mock_emotion_service.return_value = "happy,😊"
    image1=b"fake_image1"
    image2=b"fake_image2"
    files={
        "images": ("test_image1.jpg", image1, "image/jpeg"),
        "images": ("test_image2.jpg", image2, "image/jpeg")
    }
    response=await client.post("/api/v1/emotions/",files=files)
    assert response.status_code==201
    res_data=response.json()
    assert "The person in test_image2.jpg has the expression" in res_data
    assert "The person in test_image2.jpg has the expression" in res_data
    
async def test_upload_manymimage_emotion_large_image_fail(client):
    image1=b"x"*(10*1024*1024+1)
    files = {"images": ("test_image.jpg",image1, "image/jpeg")}
    response=await client.post("/api/v1/emotions/",files=files)
    assert response.status_code==400
    assert response.json()=={'detail': 'The image test_image.jpg exceeds 10MB'}

@patch("src.api.routers.emotions.EmotionAnalysis.emotion_detection")  
async def test_upload_emotion_id_pass(mock_emotion_service,client):
    mock_emotion_service.return_value = "happy,😊"
    image1=b"fake_image_upload"
    file={"images": ("test_image.jpg",image1, "image/jpeg")}
    response=await client.post("/api/v1/emotions/",files=file)
    assert response.status_code==201
    res_data = response.json()
    # assert 'test_image.jpg' in res_data

async def test_update_emotion_id_largeimage(client):
    test_id=ObjectId()
    await TestDatabaseConnect.emotion_test_collection.insert_one({
        "_id": test_id,
        "user_id": ObjectId(mock_user_id_str),
        "emotion": "happy",
        "emoji": "😊",
        "filename": "old_image.jpg"
    })
    image1=b"x"*(10*1024*1024+1)
    file={"image": ("test_image.jpg",image1, "image/jpeg")}
    response=await client.put(f"/api/v1/emotions/{str(test_id)}",files=file)
    assert response.status_code==400
    
async def test_update_emotion_id_invaliduser(client):
    test_id=ObjectId()
    wrong_id=ObjectId()
    await TestDatabaseConnect.emotion_test_collection.insert_one({
        "_id": test_id,
        "user_id": wrong_id,
        "emotion": "happy",
        "emoji": "😊",
        "filename": "old_image.jpg"
    })
    image1=b"fake_image_upload"
    file={"image": ("test_image.jpg",image1,"image/jpeg")}
    response=await client.put(f"/api/v1/emotions/{str(test_id)}",files=file)
    assert response.status_code==403
    res_data=response.json()
    assert res_data['detail'] == f'The user is not allowed to update the info in emotions id:{str(test_id)}'
    
async def test_update_emotion_id_notpresent(client):
    test_id=ObjectId()
    wrong_id=ObjectId()
    await TestDatabaseConnect.emotion_test_collection.insert_one({
        "_id": wrong_id,
        "user_id": ObjectId(mock_user_id_str),
        "emotion": "happy",
        "emoji": "😊",
        "filename": "old_image.jpg"
    })
    image1=b"fake_image_upload"
    file={"image": ("test_image.jpg",image1,"image/jpeg")}
    response=await client.put(f"/api/v1/emotions/{str(test_id)}",files=file)
    assert response.status_code==404
    res_data=response.json()
    assert res_data['detail']==f"The id: {str(test_id)} is not present"
    
@patch("src.api.routers.emotions.EmotionAnalysis.emotion_detection")  
async def test_update_emotion_id_pass(mock_emotion_service,client):
    mock_emotion_service.return_value = "happy,😊"
    test_id=ObjectId()
    await TestDatabaseConnect.emotion_test_collection.insert_one({
        "_id": test_id,
        "user_id": ObjectId(mock_user_id_str),
        "emotion": "happy",
        "emoji": "😊",
        "filename": "old_image.jpg"
    })
    image1=b"fake_image_upload"
    file={"image": ("test_image.jpg",image1,"image/jpeg")}
    response=await client.put(f"/api/v1/emotions/{str(test_id)}",files=file)
    assert response.status_code==200
    res_data=response.json()
    assert res_data['filename']=='test_image.jpg'
    
async def test_delete_emotion_id_notpresent(client):
    test_id=ObjectId()
    wrong_id=ObjectId()
    await TestDatabaseConnect.emotion_test_collection.insert_one({
        "_id": wrong_id,
        "user_id": ObjectId(mock_user_id_str),
        "emotion": "happy",
        "emoji": "😊",
        "filename": "old_image.jpg"
    })
    response=await client.delete(f"/api/v1/emotions/{str(test_id)}")
    assert response.status_code==404
    
async def test_delete_emotion_id_pass(client):
    test_id=ObjectId()
    await TestDatabaseConnect.emotion_test_collection.insert_one({
        "_id": test_id,
        "user_id": ObjectId(mock_user_id_str),
        "emotion": "happy",
        "emoji": "😊",
        "filename": "old_image.jpg"
    })
    response=await client.delete(f"/api/v1/emotions/{str(test_id)}")
    assert response.status_code==200
    assert response.json()==f'The emotion record with id: {str(test_id)} is deleted'