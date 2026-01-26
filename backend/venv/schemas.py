from pydantic import BaseModel
from typing import Optional

class AccountCreate(BaseModel):
    name: str
    email: str

class AccountRead(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        orm_mode = True

class AccountUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None

class UserCreate(BaseModel):
    email: str
    password: str


class UserRead(BaseModel):
    id: int
    email: str

    class Config:
        orm_mode = True
