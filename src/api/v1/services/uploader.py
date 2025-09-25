from fastapi import UploadFile
import os
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime, timezone
from typing import Union, List, Dict, Tuple
from mongodesu.fields import ObjectId
from src.api.v1.db.models.medias import Media
from src.api.v1.db.models.media_operation import MediaOperation

from src.api.v1.services.process_spawn import ProcessQueue
import traceback
import time


def save_file(file: UploadFile, upload_path: str):
    os.makedirs(upload_path, exist_ok=True)
    file_location = os.path.join(upload_path, file.filename)
    with open(file_location, "wb+") as file_object:
        file_object.write(file.file.read())
    file_size = os.path.getsize(file_location)
     # Save Media record in DB
    media = Media(
        file_name=file.filename,
        file_path=file_location,
        file_size=file_size
    )
    media.save()  # Insert into Mongo
    return media


def create_new_operation(media_id, type, ):
        operation = MediaOperation(
            media_id=media_id,
            operation_type=type,
            status="in_progress",
            progress=0,
            started_at=datetime.now(timezone.utc),
        )
        print("MEDIA PERATION DEBUG")
        print(operation)
        inseroneres = operation.save()
        print("INSERT ONE RES: ", inseroneres)
        return operation

def process_image(media_id: str, file_path: str, operation: Dict):
    try:
        from src.api.v1.db import connection
        processed_path = file_path
        op_type = operation.get("type")
        _operation = create_new_operation(media_id=media_id, type=op_type)
        print("Before initiating the actual work sleeping")
        time.sleep(30)
        print("After the sleep working resume")
        if op_type == "resize":
            size = tuple(operation.get("size", [800, 800]))
            processed_path = resize_image(processed_path, size)
        elif op_type == "watermark":
            text = operation.get("text", "Watermark")
            processed_path = add_watermark(processed_path, text, operation.get('font_size', 14), tuple(operation.get('color', [255, 255, 255, 128])))
        elif op_type == "reduce":
            processed_path = reduce_image_size(processed_path)

        # Update progress
        _operation.progress = 100
        _operation.status = "completed"
        # _operation.completed_at = datetime.now(timezone.utc)
        _operation.save()
        return _operation.to_dict()
    except Exception as e:
        print(e)
        traceback.print_exc()
        # operation.status = "failed"
        # operation.error_message = str(e)
        # operation.save()

    # return operation

def resize_image(image_path: str, size: Tuple[int]):
    new_path = os.path.join(os.path.dirname(image_path), "resized")
    os.makedirs(new_path, exist_ok=True)
    new_path = os.path.join(new_path, f"resized_{os.path.basename(image_path)}")

    with Image.open(image_path) as img:
        resized = img.resize(size)
        resized.save(new_path)
    return new_path
    
def add_watermark(image_path: str, watermark_text: str, font_size: float, color: Tuple[int]):
    new_path = os.path.join(os.path.dirname(image_path), "watermarked")
    os.makedirs(new_path, exist_ok=True)
    new_path = os.path.join(new_path, f"watermarked_{os.path.basename(image_path)}")

    with Image.open(image_path) as img:
        draw = ImageDraw.Draw(img)
        # _font = ImageFont.load_default()
        font = ImageFont.truetype("DejaVuSans.ttf", int(font_size))
        size = font.getlength(text=watermark_text)
        print("Size: ", size)
        # text_w, text_h = draw.textlength(text=watermark_text, font=font)
        left, upper, right, lower = draw.textbbox((0, 0), text=watermark_text, font=font)
        text_w = size
        text_h = lower - upper
        print("Text width: ", text_w)
        print("Text height: ", text_h)
        padding = 10
        pos_x = img.width - text_w - padding
        pos_y = img.height - text_h - padding
        print("Position X", pos_x)
        print("Position Y", pos_y)
        draw.text((pos_x, pos_y), watermark_text, font=font, fill=color)
        img.save(new_path)
    return new_path
    

def reduce_image_size(image_path: str):
    new_path = os.path.join(os.path.dirname(image_path), "reduced")
    os.makedirs(new_path, exist_ok=True)
    new_path = os.path.join(new_path, f"reduced_{os.path.basename(image_path)}")

    with Image.open(image_path) as img:
        if img.format in ['JPEG', 'JPG']:
            img = img.convert("RGB")
        img.save(new_path, optimize=True, quality=75)
    return new_path


pd = ProcessQueue(process_image, 2)

def process_start(media_id: str, file_path: str, operation: Dict):
    print(f"STARTING OPERATION: {media_id} -> {operation}")
    pd.put_task(media_id, file_path, operation)