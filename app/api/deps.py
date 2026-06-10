from functools import lru_cache

from app.repositories.user_repository import UserRepository
from app.services.s3_service import S3Service
from app.services.user_service import UserService


@lru_cache
def get_user_service() -> UserService:
    return UserService(UserRepository(), S3Service())
