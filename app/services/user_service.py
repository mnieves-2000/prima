import structlog
from fastapi import UploadFile

from app.models.user import UserRead
from app.repositories.user_repository import UserRepository
from app.services.s3_service import S3Service

log = structlog.get_logger()


class UserService:
    def __init__(self, repo: UserRepository, s3: S3Service) -> None:
        self.repo = repo
        self.s3 = s3

    def list_users(self) -> list[UserRead]:
        return [UserRead(**item) for item in self.repo.get_all()]

    def get_user(self, email: str) -> UserRead:
        item = self.repo.get_by_email(email)
        return UserRead(**item)

    def create_user(
        self, name: str, email: str, avatar_file: UploadFile, avatar_key: str
    ) -> UserRead:
        avatar_url = self.s3.upload_avatar(avatar_file.file, avatar_key)
        item = self.repo.create({"name": name, "email": email, "avatar_url": avatar_url})
        return UserRead(**item)
