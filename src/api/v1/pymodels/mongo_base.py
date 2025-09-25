from typing import Any, Dict
from pydantic import BaseModel, Field
from bson import ObjectId


class PyObjectId(ObjectId):
    """Custom type to validate and serialize ObjectId."""

    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v: Any) -> ObjectId:
        if isinstance(v, ObjectId):
            return v
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema: Dict[str, Any]) -> None:
        field_schema.update(type="string")


class MongoBaseModel(BaseModel):
    """BaseModel that knows how to handle ObjectId."""

    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")

    class Config:
        # This is the magic: ObjectId → str automatically
        json_encoders = {ObjectId: str}
        # populate_by_name = True
        populate_by_name = True
