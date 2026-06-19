"""文档审查业务逻辑"""
from datetime import datetime
from typing import Dict
from rag.retriever import HybridRetriever
from rag.generator import RAGGenerator

class ReviewService:
    def __init__(self, vector_store):
        self.retriever = HybridRetriever(vector_store)
        self.generator = RAGGenerator()
        self.retriever.build_bm25_index()

    async def review_document(self, content: str, filename: str) -> Dict:
        chunks = self._split_review_content(content)
        findings = []
        for i, chunk in enumerate(chunks[:10]):
            query = f"According to automotive standards, check if the following requirement is compliant: {chunk[:500]}"
            contexts = self.retriever.search(query, top_k=5)
            result = await self.generator.generate(
                f"""Review this requirement against automotive standards:
                
Requirement: {chunk[:500]}

Please analyze:
1. Determine if it's COMPLIANT, NON-COMPLIANT, or UNCERTAIN
2. If non-compliant, quote the specific standard clause  
3. Provide suggestion for improvement
""",
                contexts,
            )
            findings.append({
                "chunk_index": i,
                "snippet": chunk[:300],
                "result": result["answer"],
                "sources": result.get("sources", []),
            })

        html = self._generate_html_report(filename, findings)
        return {"filename": filename, "html_report": html, "findings": findings}

    def _split_review_content(self, content: str, chunk_size: int = 1000) -> list:
        paragraphs = content.split("\n\n")
        chunks = []
        current = ""
        for p in paragraphs:
            if len(current) + len(p) < chunk_size:
                current += p + "\n\n"
            else:
                if current:
                    chunks.append(current.strip())
                current = p + "\n\n"
        if current:
            chunks.append(current.strip())
        return chunks if chunks else [content]

    def _generate_html_report(self, filename: str, findings: list) -> str:
        rows = ""
        for f in findings:
            text = f["result"].lower()
            if "non-compliant" in text or "not compliant" in text:
                badge = '<span style="background:#ff4d4f;color:#fff;padding:2px 8px;border-radius:4px">不合规</span>'
            elif "compliant" in text and "non" not in text:
                badge = '<span style="background:#52c41a;color:#fff;padding:2px 8px;border-radius:4px">合规</span>'
            else:
                badge = '<span style="background:#faad14;color:#fff;padding:2px 8px;border-radius:4px">待确认</span>'
            rows += f"""
            <tr>
                <td>{badge}</td>
                <td style="max-width:400px">{f['snippet']}</td>
                <td style="max-width:500px"><pre style="white-space:pre-wrap;font-family:inherit;margin:0">{f['result']}</pre></td>
            </tr>"""

        return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>审查报告: {filename}</title>
<style>
body {{ font-family: -apple-system, 'Microsoft YaHei', sans-serif; padding: 40px; background: #f5f5f5; }}
h1 {{ color: #1a1a2e; }}
table {{ width: 100%; border-collapse: collapse; background: white; border-radius: 8px; overflow: hidden; }}
th {{ background: #1a1a2e; color: white; padding: 12px; text-align: left; }}
td {{ padding: 12px; border-bottom: 1px solid #eee; vertical-align: top; }}
tr:hover {{ background: #fafafa; }}
</style></head>
<body>
<h1>文档审查报告</h1>
<p>审查文件: <strong>{filename}</strong></p>
<p>审查时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
<table>
<tr><th>状态</th><th>原文摘要</th><th>审查结果</th></tr>
{rows}
</table>
</body></html>"""