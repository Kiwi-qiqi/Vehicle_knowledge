"""LLM 问答生成器 (Ollama)"""
import httpx
from typing import List, Dict
from config import settings

class RAGGenerator:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.OLLAMA_MODEL

    def _build_prompt(self, query: str, contexts: List[Dict], conversation_history: List[Dict] = None) -> str:
        context_text = ""
        for i, ctx in enumerate(contexts):
            meta = ctx.get("metadata", {})
            source = f"{meta.get('document_name', 'Unknown')} | Page {meta.get('page_number', 'N/A')}"
            if meta.get("section_title"):
                source += f" | {meta['section_title']}"
            context_text += f"\n--- Source {i+1} [{source}] ---\n{ctx['content']}\n"

        history_text = ""
        if conversation_history:
            for msg in conversation_history[-6:]:
                role = "User" if msg["role"] == "user" else "Assistant"
                history_text += f"{role}: {msg['content']}\n"

        prompt = f"""You are an expert in automotive software standards (ISO, SAE, Autosar, UDS, CAN, LIN, etc.).

Use the following retrieved document excerpts to answer the user's question. 
- If the answer is found in the excerpts, quote the relevant parts and cite the source (Source number, document, page).
- If the answer is not found, say "The knowledge base does not contain sufficient information to answer this question."
- When citing tables, describe the data clearly.
- Keep answers professional and concise.

{history_text}

Retrieved Context:
{context_text}

User Question: {query}

Answer:"""
        return prompt

    async def generate(self, query: str, contexts: List[Dict], conversation_history: List[Dict] = None) -> Dict:
        # Limit contexts to top 3 to keep prompt size manageable
        top_contexts = contexts[:3]
        prompt = self._build_prompt(query, top_contexts, conversation_history)
        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {"temperature": 0.3, "num_predict": 1024},
                    },
                )
                response.raise_for_status()
                data = response.json()
                return {
                    "answer": data.get("response", ""),
                    "sources": [
                        {
                            "document_name": ctx.get("metadata", {}).get("document_name", ""),
                            "page_number": ctx.get("metadata", {}).get("page_number", 0),
                            "section_title": ctx.get("metadata", {}).get("section_title", ""),
                            "content_type": ctx.get("metadata", {}).get("content_type", "text"),
                            "snippet": ctx.get("content", "")[:300],
                        }
                        for ctx in top_contexts[:5]
                    ],
                }
        except httpx.ConnectError:
            snippets = "\n\n".join([
                f"Source {i+1} (Page {c.get('metadata', {}).get('page_number', '?')}): {c.get('content', '')[:200]}..."
                for i, c in enumerate(contexts[:3])
            ])
            return {
                "answer": f"[Ollama 未运行，以下为离线检索结果]\n\n{snippets}",
                "sources": [],
            }