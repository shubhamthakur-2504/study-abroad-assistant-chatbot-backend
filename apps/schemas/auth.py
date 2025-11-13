from pydantic import BaseModel
from typing import Optional


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str
    exp: int
    iat: Optional[int] = None

class AccessToken(BaseModel):
    access_token: str
    token_type: str = "bearer"