from pydantic import BaseModel, Field


class _ORMBase(BaseModel):
    model_config = {"from_attributes": True}

class Token(BaseModel):
    access_token: str
    token_type: str

class UserBase(_ORMBase):
    username: str = Field(min_length=3, max_length=50)

class UserCreate(UserBase):
    password: str = Field(min_length=6, max_length=128)

class User(UserBase):
    id: int
    is_active: bool

class BlockCreate(BaseModel):
    blocked_username: str

class WebSocketEvent(BaseModel):
    type: str = Field(min_length=1, max_length=50)
    payload: dict = {}
