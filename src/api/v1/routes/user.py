from fastapi import APIRouter
from src.api.v1.controller import user as user_controller

user_router = APIRouter(prefix='/users', tags=['Users'])

@user_router.get('/')
def get_user():
    return user_controller.get_all_user()

