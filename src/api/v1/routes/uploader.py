from fastapi import APIRouter, UploadFile
from fastapi import Query
from src.api.v1.controller import uploader as uploader_controller
from typing import List, Dict

upload_router = APIRouter(prefix="/uploader", tags=["Uploader"])

@upload_router.post('/upload')
async def uploader(file: UploadFile):
    return await uploader_controller.upload_file_controller(file=file)

@upload_router.post('/process/{media_id}')
async def process_file(media_id: str, operations: List[Dict]):
    return await uploader_controller.process_file_controller(media_id=media_id, operations=operations)

@upload_router.get('/medias')
def get_all_medias():
    return uploader_controller.get_all_medias_controller()

@upload_router.get('/media/{media_id}')
def get_media_with_operations(media_id: str):
    return uploader_controller.get_media_with_operations_controller(media_id=media_id)

@upload_router.get("/media")
def get_media_by_id(media_id: str = Query(None)):
    media = uploader_controller.get_media(media_id)
    if not media:
        return {"error": "Media not found"}
    return {"media": media}