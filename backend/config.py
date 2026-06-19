"""全局配置"""
import os
from pydantic_settings import BaseSettings

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Settings(BaseSettings):
    APP_NAME: str = "Vehicle Knowledge Base"
    APP_VERSION: str = "1.0.0"
    SECRET_KEY: str = "vehicle-kb-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    DATA_DIR: str = os.path.join(BASE_DIR, "data")
    SQLITE_URL: str = f"sqlite:///{os.path.join(BASE_DIR, 'data', 'vehicle_kb.db')}"
    CHROMA_PERSIST_DIR: str = os.path.join(BASE_DIR, "data", "chroma")
    UPLOAD_DIR: str = os.path.join(BASE_DIR, "data", "uploads")

    EMBEDDING_MODEL_EN: str = os.path.join(BASE_DIR, "models", "bge-small-en-v1.5")
    EMBEDDING_MODEL_ZH: str = os.path.join(BASE_DIR, "models", "bge-large-zh-v1.5")
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5:7b"

    CHUNK_SIZE: int = 800
    CHUNK_OVERLAP: int = 150
    RETRIEVAL_TOP_K: int = 8

    class Config:
        env_file = ".env"

settings = Settings()