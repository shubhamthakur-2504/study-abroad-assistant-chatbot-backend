from pydantic import BaseModel
from typing import List, Optional, Any
from .document import DocumentOut

class ChatMessage(BaseModel):
    role: str
    content: str
    citations: Optional[List[Any]] = None


class ChatCreate(BaseModel):
    question: str
    docId: Optional[int] = None


class ChatOut(BaseModel):
    id: int
    user_id: int
    messages: List[ChatMessage]
    created_at: str
    title: Optional[str] = None
    token_usage: Optional[int] = None
    doc_id: Optional[int] = None
    document: Optional[DocumentOut] = None
    model_config = {"from_attributes": True}