"""文档切片策略"""
from typing import List, Dict
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import settings

class DocumentChunker:
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            separators=["\n\n## ", "\n\n### ", "\n\n", "\n", ". ", " ", ""],
            length_function=len,
        )

    def chunk_text(self, pages: List[Dict], doc_metadata: Dict) -> List[Dict]:
        chunks = []
        for page in pages:
            page_num = page["page_number"]
            text = page["text"]
            if not text.strip():
                continue
            splits = self.text_splitter.split_text(text)
            for i, split in enumerate(splits):
                if not split.strip():
                    continue
                chunks.append({
                    "content": split.strip(),
                    "metadata": {
                        **doc_metadata,
                        "page_number": page_num,
                        "chunk_index": i,
                        "content_type": "text",
                    }
                })
        return chunks

    def chunk_tables(self, tables: List[Dict], doc_metadata: Dict) -> List[Dict]:
        import json
        chunks = []
        for table in tables:
            chunks.append({
                "content": table["text_repr"],
                "metadata": {
                    **doc_metadata,
                    "page_number": table["page_number"],
                    "content_type": "table",
                    "table_data": json.dumps(table["data"], ensure_ascii=False),
                    "rows": table["rows"],
                    "cols": table["cols"],
                }
            })
        return chunks

    def chunk_sections(self, sections: List[Dict], doc_metadata: Dict) -> List[Dict]:
        chunks = []
        for section in sections:
            if not section["content"].strip():
                continue
            chunk_text = f"## {section['title']}\n\n{section['content']}"
            if len(chunk_text) > settings.CHUNK_SIZE * 2:
                splits = self.text_splitter.split_text(chunk_text)
                for i, split in enumerate(splits):
                    chunks.append({
                        "content": split.strip(),
                        "metadata": {
                            **doc_metadata,
                            "section_title": section["title"],
                            "start_page": section["start_page"],
                            "content_type": "section",
                            "chunk_index": i,
                        }
                    })
            else:
                chunks.append({
                    "content": chunk_text.strip(),
                    "metadata": {
                        **doc_metadata,
                        "section_title": section["title"],
                        "start_page": section["start_page"],
                        "content_type": "section",
                    }
                })
        return chunks