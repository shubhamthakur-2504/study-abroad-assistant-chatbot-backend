from pydantic import BaseModel
from typing import Optional


class Token(BaseModel):
    token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str
    exp: int
    iat: Optional[int] = None