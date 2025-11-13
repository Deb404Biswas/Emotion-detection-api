from google import genai
from google.genai import types
from dotenv import load_dotenv,find_dotenv
from fastapi import HTTPException

try:
    load_dotenv(find_dotenv())
    gemini_client = genai.Client()
except Exception as e:
    raise HTTPException(status_code=500,detail=f"Error:{e}")

class EmotionAnalysis:
    async def emotion_detection(image):
        try:
            prompt="""The image should contain the image of a person. If the image is not of a person\
                    then reply with 'Not a person' , if the image is not clear not blurry or you are not able to analyse it\
                    then reply with 'Not a clear image', if the image is of a person then analyse the emotion of the person\
                    in the image and only reply in python string format where the first value is emotion and the next value is emoji. example output: happy,😊\
                    If emotion is Happy, then emoji is 😊.\
                    If emotion is Sad, then emoji is 😢.\
                    If emotion is Angry, then emoji is 😣.\
                    If emotion is Surprised, then emoji is 😮.\
                    If emotion is Neutral, then emoji is 😐.\
                    If emotion is Fearful, then emoji is 😨.\
                    If emotion is Disgusted, then emoji is 😣."""

            image_bytes=await image.read()
            response=gemini_client.models.generate_content(
                model='gemini-2.5-flash',
                contents=[
                    types.Part.from_bytes(
                        data=image_bytes,
                        mime_type=image.content_type,
                    ),
                    prompt
                ]
            )
            return response.text
        except:
            raise HTTPException(status_code=503,detail="The server is overloaded. Try again!")