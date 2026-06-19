"""FastAPI 应用入口"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from config import settings
from database import init_db

app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()
    _ensure_admin()

def _ensure_admin():
    from database import SessionLocal
    from models import User
    from auth import hash_password
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.username == "admin").first()
        if not existing:
            admin = User(
                username="admin", email="admin@vehicle-kb.local",
                hashed_password=hash_password("admin123"),
                is_admin=True, is_active=True,
            )
            db.add(admin)
            db.commit()
            print("[Init] Admin account created: admin / admin123")
    finally:
        db.close()

@app.get("/api/health")
def health():
    return {"status": "ok", "version": settings.APP_VERSION}

from routers import auth_router, kb_router, chat_router, review_router
app.include_router(auth_router.router, prefix="/api/auth", tags=["Auth"])
app.include_router(kb_router.router, prefix="/api/kb", tags=["KB"])
app.include_router(chat_router.router, prefix="/api/chat", tags=["Chat"])
app.include_router(review_router.router, prefix="/api/review", tags=["Review"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)