"""对话业务逻辑"""
from typing import List, Dict
from sqlalchemy.orm import Session
from models import Conversation, Message
from rag.retriever import HybridRetriever
from rag.generator import RAGGenerator

class ChatService:
    def __init__(self, db: Session, vector_store):
        self.db = db
        self.retriever = HybridRetriever(vector_store)
        self.generator = RAGGenerator()
        self.retriever.build_bm25_index()

    def get_or_create_conversation(self, user_id: int, conv_id: int = None, title: str = None) -> Conversation:
        if conv_id:
            conv = self.db.query(Conversation).filter(
                Conversation.id == conv_id, Conversation.user_id == user_id
            ).first()
            if conv:
                return conv
        conv = Conversation(user_id=user_id, title=title or "新对话")
        self.db.add(conv)
        self.db.commit()
        self.db.refresh(conv)
        return conv

    def get_history(self, conv_id: int) -> List[Dict]:
        messages = self.db.query(Message).filter(
            Message.conversation_id == conv_id
        ).order_by(Message.created_at).all()
        return [{"role": m.role, "content": m.content} for m in messages]

    async def ask(self, user_id: int, question: str, conv_id: int = None) -> Dict:
        conv = self.get_or_create_conversation(user_id, conv_id)
        history = self.get_history(conv.id)

        user_msg = Message(conversation_id=conv.id, role="user", content=question)
        self.db.add(user_msg)
        self.db.commit()

        contexts = self.retriever.search(question, top_k=8)
        result = await self.generator.generate(question, contexts, history)

        assistant_msg = Message(
            conversation_id=conv.id,
            role="assistant",
            content=result["answer"],
            sources=result.get("sources", []),
        )
        self.db.add(assistant_msg)

        if conv.title == "新对话":
            conv.title = question[:50]

        self.db.commit()
        return {
            "conversation_id": conv.id,
            "answer": result["answer"],
            "sources": result.get("sources", []),
        }

    def list_conversations(self, user_id: int) -> List[Dict]:
        convs = self.db.query(Conversation).filter(
            Conversation.user_id == user_id
        ).order_by(Conversation.updated_at.desc()).all()
        return [
            {"id": c.id, "title": c.title, "created_at": c.created_at.isoformat(),
             "updated_at": c.updated_at.isoformat()}
            for c in convs
        ]

    def get_messages(self, user_id: int, conv_id: int) -> List[Dict]:
        conv = self.db.query(Conversation).filter(
            Conversation.id == conv_id, Conversation.user_id == user_id
        ).first()
        if not conv:
            return []
        messages = self.db.query(Message).filter(
            Message.conversation_id == conv_id
        ).order_by(Message.created_at).all()
        return [
            {"id": m.id, "role": m.role, "content": m.content,
             "sources": m.sources, "created_at": m.created_at.isoformat()}
            for m in messages
        ]