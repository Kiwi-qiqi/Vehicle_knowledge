"""对话路由"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_user
from models import User, Conversation
from services.chat_service import ChatService
from rag.embedder import Embedder
from rag.vector_store import VectorStore

router = APIRouter()
embedder = Embedder()
vector_store = VectorStore(embedder)

def get_chat_service(db: Session = Depends(get_db)):
    return ChatService(db, vector_store)

class AskRequest(BaseModel):
    question: str
    conversation_id: int = None

@router.post("/ask")
async def ask(
    req: AskRequest,
    current_user: User = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service),
):
    result = await chat_service.ask(current_user.id, req.question, req.conversation_id)
    return result

@router.get("/conversations")
def list_conversations(
    current_user: User = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service),
):
    return chat_service.list_conversations(current_user.id)

@router.get("/conversations/{conv_id}/messages")
def get_messages(
    conv_id: int,
    current_user: User = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service),
):
    return chat_service.get_messages(current_user.id, conv_id)

@router.delete("/conversations/{conv_id}")
def delete_conversation(
    conv_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = db.query(Conversation).filter(
        Conversation.id == conv_id, Conversation.user_id == current_user.id
    ).first()
    if not conv:
        raise HTTPException(404, "Conversation not found")
    db.delete(conv)
    db.commit()
    return {"message": "Deleted"}