from pydantic import BaseModel
from typing import Optional


class DocumentCreate(BaseModel):
    name: str
    country: Optional[str]


class DocumentOut(BaseModel):
    id: int
    name: str
    filename: str
    country: Optional[str]


    class Config:
        orm_mode = True