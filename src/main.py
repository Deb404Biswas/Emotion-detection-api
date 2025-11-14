from fastapi import FastAPI
from .api.routers import emotions,auth

app=FastAPI()

@app.get("/healthy")
async def heathy():
    return {"status":"healthy"}

app.include_router(emotions.router)
app.include_router(auth.router)