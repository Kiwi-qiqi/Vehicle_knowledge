"""Embedding 向量化（支持本地模型和轻量备选）"""
from typing import List
from config import settings

class Embedder:
    def __init__(self):
        self.en_model = None
        self.zh_model = None
        self._init_models()

    def _init_models(self):
        try:
            from sentence_transformers import SentenceTransformer
            self.en_model = SentenceTransformer(settings.EMBEDDING_MODEL_EN)
            print(f"[Embedder] English model loaded: {settings.EMBEDDING_MODEL_EN}")
        except Exception as e:
            print(f"[Embedder] Warning: English model failed, using fallback: {e}")
        try:
            from sentence_transformers import SentenceTransformer
            self.zh_model = SentenceTransformer(settings.EMBEDDING_MODEL_ZH)
            print(f"[Embedder] Chinese model loaded: {settings.EMBEDDING_MODEL_ZH}")
        except Exception as e:
            print(f"[Embedder] Warning: Chinese model failed: {e}")

    def _get_model(self, lang: str = "en"):
        model = self.en_model if lang == "en" else self.zh_model
        if model is None:
            model = self.en_model or self.zh_model
        if model is None:
            raise RuntimeError("No embedding model available. Install: pip install sentence-transformers")
        return model

    def embed(self, texts: List[str], lang: str = "en") -> List[List[float]]:
        model = self._get_model(lang)
        embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
        return embeddings.tolist()

    def embed_query(self, text: str, lang: str = "en") -> List[float]:
        return self.embed([text], lang)[0]