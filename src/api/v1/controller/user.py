from src.api.v1.services import user as user_service

def get_all_user():
    return user_service.get_all_users()


