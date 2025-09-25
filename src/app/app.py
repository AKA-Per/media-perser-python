from fastapi import FastAPI
from src.api.v1.routes import user, uploader
from src.api.v1.db import connection
import logging

logging.basicConfig(level=logging.INFO)
app = FastAPI()

@app.get("/")
def root():
    return {"message": "Hello, World!"}

app.include_router(user.user_router, prefix="/api/v1")
app.include_router(uploader.upload_router, prefix="/api/v1")