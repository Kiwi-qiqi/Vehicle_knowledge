"""审查路由"""
from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_user
from models import User, ReviewReport
from services.review_service import ReviewService
from rag.embedder import Embedder
from rag.vector_store import VectorStore

router = APIRouter()
embedder = Embedder()
vector_store = VectorStore(embedder)

@router.post("/review")
async def review_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    content = await file.read()
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        try:
            text = content.decode("gbk")
        except:
            text = content.decode("latin-1")

    service = ReviewService(vector_store)
    result = await service.review_document(text, file.filename)

    report = ReviewReport(
        user_id=current_user.id,
        original_filename=file.filename,
        content=result["html_report"],
    )
    db.add(report)
    db.commit()

    return {"html_report": result["html_report"], "findings_count": len(result["findings"])}

@router.get("/reports")
def list_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    reports = db.query(ReviewReport).filter(
        ReviewReport.user_id == current_user.id
    ).order_by(ReviewReport.created_at.desc()).all()
    return [{"id": r.id, "filename": r.original_filename, "created_at": r.created_at.isoformat()} for r in reports]