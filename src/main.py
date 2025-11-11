from fastapi import FastAPI
from api.routers import emotions

app=FastAPI()

app.include_router(emotions.router)