from pydantic import BaseModel, EmailStr, Field
from uuid import UUID

class UserBase(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)

class UserCreate(UserBase):
    pass

class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    class Config:
        orm_mode = True

class User(UserBase):
    id: UUID

class Token(BaseModel):
    access_token: str
    token_type: str