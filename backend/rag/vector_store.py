"""ChromaDB 向量数据库操作"""
import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Optional
from config import settings

class VectorStore:
    def __init__(self, embedder):
        self.embedder = embedder
        self.client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIR,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self.collection_name = "vehicle_kb"
        self._ensure_collection()

    def _ensure_collection(self):
        try:
            self.collection = self.client.get_collection(self.collection_name)
        except Exception:
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"},
            )

    def add_document(self, chunks: List[Dict], doc_id: str) -> int:
        if not chunks:
            return 0
        texts = [c["content"] for c in chunks]
        embeddings = self.embedder.embed(texts)
        metadatas = [c["metadata"] for c in chunks]
        ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
        self.collection.add(
            ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas,
        )
        return len(chunks)

    def search(self, query: str, top_k: int = None, filters: Optional[Dict] = None) -> List[Dict]:
        if top_k is None:
            top_k = settings.RETRIEVAL_TOP_K
        query_embedding = self.embedder.embed_query(query)
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=filters if filters else None,
            include=["documents", "metadatas", "distances"],
        )
        formatted = []
        if results["ids"] and results["ids"][0]:
            for i in range(len(results["ids"][0])):
                formatted.append({
                    "id": results["ids"][0][i],
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "score": 1 - results["distances"][0][i],
                })
        return formatted

    def delete_document(self, doc_id: str):
        existing = self.collection.get(where={"document_id": doc_id})
        if existing["ids"]:
            self.collection.delete(ids=existing["ids"])

    def get_stats(self) -> Dict:
        count = self.collection.count()
        return {"total_chunks": count}

    def get_all_documents(self):
        return self.collection.get(include=["documents", "metadatas"])