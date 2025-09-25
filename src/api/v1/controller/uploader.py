from fastapi import UploadFile
from src.api.v1.services.uploader import save_file, process_image, process_start
from src.api.v1.services.media import get_all_medias, get_media_with_operations, get_media_by_id
from fastapi import HTTPException
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
import os
from typing import List, Dict
from bson.json_util import loads, dumps
from src.api.v1.pymodels.mongo_base import MongoBaseModel

UPLOAD_FOLDER = "uploads"


# 1. Upload a file -> Save into media -> Return the media object as a response
async def upload_file_controller(file: UploadFile):
    if not file:
        raise HTTPException(status_code=400, detail="No file provided")

    media = save_file(file, UPLOAD_FOLDER)
    _media = media.to_dict()
    _media['_id'] = str(_media['_id'])
    return _media


# 2. Perform operation/s on a file based on the file id passed
async def process_file_controller(media_id: str, operations: List[Dict]):
    # Find media
    media = get_media_with_operations(media_id)
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")
    
    file_path = media['media']["file_path"]

    # Ensure file exists on disk
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found on server")

    # Call service to process and record operations
    for operation in operations:
        operation = process_start(media_id, file_path, operation=operation)
    return {"message":"All task submitted"}


# 3. Get all medias and their operations
def get_all_medias_controller():
    medias = get_all_medias()
    result = []
    for m in medias:
        m["media"] = {**m["media"], "_id": str(m["media"]["_id"])}
        m["operations"] = [
            {**op, "_id": str(op["_id"]), "media_id": str(op["media_id"])} for op in m["operations"]
        ]
        result.append(m)
    return JSONResponse(content={"medias": jsonable_encoder(result)})


# 4. Get specific media and its operations
def get_media_with_operations_controller(media_id: str):
    media_data = get_media_with_operations(media_id)
    if not media_data:
        raise HTTPException(status_code=404, detail="Media not found")
    return media_data

def get_media(media_id: str):
    media = get_media_by_id(media_id)
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")
    media = media.to_dict()
    media["_id"] = str(media["_id"])
    return media