"""知识库管理路由"""
import os
import uuid
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Form, Query
from sqlalchemy.orm import Session
from typing import Optional
from database import get_db
from models import Document, Tag
from auth import get_current_user, get_admin_user
from services.kb_service import KBService
from rag.embedder import Embedder
from rag.vector_store import VectorStore
from config import settings

router = APIRouter()
embedder = Embedder()
vector_store = VectorStore(embedder)

def get_kb_service(db: Session = Depends(get_db)):
    return KBService(db, embedder, vector_store)

@router.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    tag_ids: str = Form(""),
    current_user=Depends(get_admin_user),
    kb_service: KBService = Depends(get_kb_service),
):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(400, "Only PDF files are supported")
    filename = f"{uuid.uuid4().hex}_{file.filename}"
    file_path = os.path.join(settings.UPLOAD_DIR, filename)
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)
    tag_id_list = [int(t) for t in tag_ids.split(",") if t.strip()] if tag_ids else []
    doc = kb_service.process_pdf(file_path, file.filename, tag_id_list)
    return {"id": doc.id, "status": doc.status, "chunk_count": doc.chunk_count}

@router.get("/documents")
def list_documents(
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    query = db.query(Document)
    if status:
        query = query.filter(Document.status == status)
    docs = query.order_by(Document.created_at.desc()).all()
    return [{
        "id": d.id, "original_name": d.original_name,
        "page_count": d.page_count, "status": d.status,
        "standard_number": d.standard_number,
        "chunk_count": d.chunk_count, "created_at": d.created_at.isoformat(),
        "tags": [{"id": t.id, "name": t.name, "color": t.color} for t in d.tags],
    } for d in docs]

@router.delete("/documents/{doc_id}")
def delete_document(
    doc_id: int,
    current_user=Depends(get_admin_user),
    kb_service: KBService = Depends(get_kb_service),
):
    success = kb_service.delete_document(doc_id)
    if not success:
        raise HTTPException(404, "Document not found")
    return {"message": "Deleted"}

@router.post("/tags")
def create_tag(
    name: str = Form(...), category: str = Form(...), color: str = Form("#1890ff"),
    db: Session = Depends(get_db),
    current_user=Depends(get_admin_user),
):
    tag = Tag(name=name, category=category, color=color)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return {"id": tag.id, "name": tag.name, "category": tag.category, "color": tag.color}

@router.get("/tags")
def list_tags(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return [{"id": t.id, "name": t.name, "category": t.category, "color": t.color} for t in db.query(Tag).all()]

@router.delete("/tags/{tag_id}")
def delete_tag(tag_id: int, db: Session = Depends(get_db), current_user=Depends(get_admin_user)):
    tag = db.query(Tag).filter(Tag.id == tag_id).first()
    if not tag:
        raise HTTPException(404, "Tag not found")
    db.delete(tag)
    db.commit()
    return {"message": "Deleted"}