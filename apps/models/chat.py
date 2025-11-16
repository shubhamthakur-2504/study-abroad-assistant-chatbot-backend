from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSON
from ..db.base import Base


class Chat(Base):
    __tablename__ = "chats"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    messages = Column(JSON, nullable=False)  # store chat as JSON array
    token_usage = Column(Integer, nullable=True)
    title = Column(String, nullable=True)  # optional descriptive title
    doc_id = Column(Integer, ForeignKey("documents.id"))
    document = relationship("Document", back_populates="chats")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<Chat id={self.id} title={self.title}>"