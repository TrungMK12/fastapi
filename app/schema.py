from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, EmailStr

class Post(BaseModel):
    title: str
    content: str
    published: bool = True

class Users_r(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime
    class Config:
        from_attributes = True

class Post_r(BaseModel):
    title: str
    content: str
    owner: Users_r
    class Config:
        from_attributes = True

class Users(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[int] = None

class Votes(BaseModel):
    post_id: int
    dir: Literal[0,1]

class Vote_r(BaseModel):
    post: Post_r
    voted: int
    class Config:
        from_attributes = True
