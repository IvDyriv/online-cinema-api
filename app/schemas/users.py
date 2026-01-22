from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    group_id: int


class UserRead(BaseModel):
    id: int
    email: EmailStr
    is_active: bool
    group_id: int

    class Config:
        from_attributes = True
