import uuid

import structlog
from fastapi import APIRouter, Depends, File, Form, UploadFile
from pydantic import EmailStr

from app.api.deps import get_user_service
from app.models.user import UserRead
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])
log = structlog.get_logger()


@router.get("/", response_model=list[UserRead])
def list_users(svc: UserService = Depends(get_user_service)) -> list[UserRead]:
    log.info("list_users")
    return svc.list_users()


@router.get("/{email}", response_model=UserRead)
def get_user(email: str, svc: UserService = Depends(get_user_service)) -> UserRead:
    log.info("get_user", email=email)
    return svc.get_user(email)


@router.post("/", response_model=UserRead, status_code=201)
def create_user(
    name: str = Form(...),
    email: EmailStr = Form(...),
    avatar: UploadFile = File(...),
    svc: UserService = Depends(get_user_service),
) -> UserRead:
    log.info("create_user", email=email)
    key = f"avatars/{uuid.uuid4()}/{avatar.filename}"
    return svc.create_user(name=name, email=email, avatar_file=avatar, avatar_key=key)
