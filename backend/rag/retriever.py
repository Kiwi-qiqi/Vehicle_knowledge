"""混合检索器：向量检索 + BM25 关键词检索"""
import re
from typing import List, Dict
from rank_bm25 import BM25Okapi
from config import settings

class HybridRetriever:
    def __init__(self, vector_store):
        self.vector_store = vector_store
        self.bm25_index = None
        self.bm25_documents = []
        self.bm25_metadatas = []

    def build_bm25_index(self):
        all_data = self.vector_store.get_all_documents()
        if not all_data["ids"]:
            return
        self.bm25_documents = all_data["documents"]
        self.bm25_metadatas = all_data["metadatas"] if all_data["metadatas"] else []
        corpus = [self._tokenize(doc) for doc in self.bm25_documents]
        self.bm25_index = BM25Okapi(corpus)

    def _tokenize(self, text: str) -> List[str]:
        return re.findall(r'[a-zA-Z0-9]+|[\u4e00-\u9fff]', text.lower())

    def search(self, query: str, top_k: int = 8) -> List[Dict]:
        dense_results = self.vector_store.search(query, top_k=top_k)
        sparse_results = []
        if self.bm25_index:
            tokenized_query = self._tokenize(query)
            bm25_scores = self.bm25_index.get_scores(tokenized_query)
            if len(bm25_scores) > 0:
                top_indices = sorted(range(len(bm25_scores)), key=lambda i: bm25_scores[i], reverse=True)[:top_k]
                max_score = max(bm25_scores.max(), 1)
                for idx in top_indices:
                    sparse_results.append({
                        "id": f"bm25_{idx}",
                        "content": self.bm25_documents[idx],
                        "metadata": self.bm25_metadatas[idx] if idx < len(self.bm25_metadatas) else {},
                        "score": float(bm25_scores[idx] / max_score),
                    })
        merged = self._reciprocal_rank_fusion(dense_results, sparse_results, k=60)
        return merged[:top_k]

    def _reciprocal_rank_fusion(self, dense: List[Dict], sparse: List[Dict], k: int = 60) -> List[Dict]:
        scores = {}
        contents = {}
        for rank, item in enumerate(dense):
            meta = item.get("metadata", {})
            key = f"{meta.get('document_id', '')}_{meta.get('page_number', '')}_{rank}"
            scores[key] = scores.get(key, 0) + 1 / (k + rank + 1)
            contents[key] = item
        for rank, item in enumerate(sparse):
            meta = item.get("metadata", {})
            key = f"{meta.get('document_id', '')}_{meta.get('page_number', '')}_bm25_{rank}"
            scores[key] = scores.get(key, 0) + 1 / (k + rank + 1)
            if key not in contents:
                contents[key] = item
        sorted_keys = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)
        return [contents[key] for key in sorted_keys]