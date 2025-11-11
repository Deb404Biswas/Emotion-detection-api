from fastapi import FastAPI
from api.routers import emotions,auth

app=FastAPI()

app.include_router(emotions.router)
app.include_router(auth.router)