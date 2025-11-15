from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..db.session import get_db
from ..api.deps import get_current_user
from ..schemas.chat import ChatCreate
from ..services.rag import answer_query
from ..models.chat import Chat
import json


router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/query")
def start_chat(payload: ChatCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    # call RAG pipeline
    print("Received question:", payload.question)
    print("Document ID:", payload.docId)
    result = answer_query(question=payload.question, doc_id=payload.docId, history="")

    # persist chat
    chat = Chat(user_id=current_user.id, messages=json.dumps([{"role": "user", "content": payload.question}, {"role": "assistant", "content": result.get("answer")}]), token_usage=result.get("token_usage"), title=result.get("title"))
    db.add(chat)
    db.commit()
    db.refresh(chat)

    return {"answer": result.get("answer"), "sources": result.get("sources", []), "chat_id": chat.id}


@router.post("/query/{chat_id}")
def continue_chat(chat_id: int, payload: ChatCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.user_id == current_user.id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")

    history = json.loads(chat.messages)
    history_text = "\n".join(f"{m['role']}: {m['content']}" for m in history)

    result = answer_query(question=payload.question, doc_id=payload.docId, history=history_text)

    # Add messages
    history.append({"role": "user", "content": payload.question})
    history.append({"role": "assistant", "content": result["answer"]})

    chat.messages = json.dumps(history)
    db.commit()


    return {"answer": result["answer"], "sources": result.get("sources", []), "chat_id": chat.id}


@router.get("/history")
def get_chat_history(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    chats = db.query(Chat).filter(Chat.user_id == current_user.id).all()
    history = []
    for chat in chats:
        messages = json.loads(chat.messages)
        history.append({
            "chat_id": chat.id,
            "title": chat.title,
            "messages": messages,
            "user_id": chat.user_id,
            "created_at": chat.created_at,
        })
    return history