from pydantic import BaseModel
from typing import List, Optional, Any


class ChatMessage(BaseModel):
    role: str
    content: str
    citations: Optional[List[Any]] = None


class ChatCreate(BaseModel):
    messages: str
    docId: Optional[int] = None


class ChatOut(BaseModel):
    id: int
    user_id: int
    messages: List[ChatMessage]
    created_at: str
    title: Optional[str] = None
    token_usage: Optional[int] = None
    class Config:
        orm_mode = True