from enum import Enum
from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel, EmailStr
from pydantic.generics import GenericModel


class UserBase(BaseModel):
    username : str
    email : EmailStr

class UserCreate(UserBase):
    password : str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email : Optional[str] = None
    password : Optional[str] = None

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: str
    
    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token : str
    token_type : str

class AdminUserCreate(UserCreate):
    role: str

T = TypeVar("T")

class ResponseDetail(GenericModel,Generic[T]):
    data : Optional[T]
    message : str
    statusCode:int
    errorCode : Optional[str]=None
    
class GenericResponse(GenericModel,Generic[T]):
    detail : ResponseDetail[T]


class UserRole(str, Enum):
    admin = "admin"
    user = "user"


