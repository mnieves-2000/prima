from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    avatar_url: str


class UserRead(BaseModel):
    name: str
    email: EmailStr
    avatar_url: str


class UserInDB(UserRead):
    pass
