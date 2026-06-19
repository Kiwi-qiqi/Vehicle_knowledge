"""知识库业务逻辑"""
import os
import re
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from models import Document, Tag
from config import settings
from rag.pdf_processor import PDFProcessor, OCRProcessor
from rag.chunker import DocumentChunker
from rag.vector_store import VectorStore

class KBService:
    def __init__(self, db: Session, embedder, vector_store: VectorStore):
        self.db = db
        self.embedder = embedder
        self.vector_store = vector_store
        self.chunker = DocumentChunker()

    def process_pdf(self, file_path: str, original_name: str, tag_ids: List[int] = None) -> Document:
        doc = Document(
            filename=os.path.basename(file_path),
            original_name=original_name,
            file_size=os.path.getsize(file_path),
            status="processing",
        )
        self.db.add(doc)
        self.db.commit()
        self.db.refresh(doc)

        try:
            processor = PDFProcessor(file_path)
            meta = processor.extract_metadata()
            doc.page_count = meta["page_count"]
            doc.standard_number = self._detect_standard_number(meta)

            pages = processor.extract_text_by_page()
            tables = processor.extract_tables()
            sections = processor.detect_sections()

            img_dir = os.path.join(settings.DATA_DIR, "images", str(doc.id))
            images = processor.extract_images(img_dir)
            ocr_texts = []
            for img in images:
                ocr_text = OCRProcessor.ocr_image(img["path"])
                if ocr_text:
                    ocr_texts.append({
                        "page_number": img["page_number"],
                        "text": f"[Image OCR from page {img['page_number']}]: {ocr_text}",
                    })

            processor.close()

            doc_metadata = {
                "document_id": str(doc.id),
                "document_name": original_name,
                "standard_number": doc.standard_number or "",
            }

            text_chunks = self.chunker.chunk_text(pages, doc_metadata)
            table_chunks = self.chunker.chunk_tables(tables, doc_metadata)
            section_chunks = self.chunker.chunk_sections(sections, doc_metadata)

            ocr_chunks = []
            for ocr_item in ocr_texts:
                ocr_chunks.append({
                    "content": ocr_item["text"],
                    "metadata": {
                        **doc_metadata,
                        "page_number": ocr_item["page_number"],
                        "content_type": "ocr_text",
                    }
                })

            all_chunks = text_chunks + table_chunks + section_chunks + ocr_chunks
            chunk_count = self.vector_store.add_document(all_chunks, str(doc.id))

            doc.status = "completed"
            doc.chunk_count = chunk_count

            if tag_ids:
                tags = self.db.query(Tag).filter(Tag.id.in_(tag_ids)).all()
                doc.tags = tags

            self.db.commit()
            self.db.refresh(doc)
            return doc

        except Exception as e:
            doc.status = "failed"
            doc.error_message = str(e)
            self.db.commit()
            raise

    def _detect_standard_number(self, meta: Dict) -> Optional[str]:
        title = meta.get("title", "") or meta.get("subject", "")
        patterns = [
            r'ISO\s+\d+[-:]\d+',
            r'SAE\s+J\d+',
            r'IEC\s+\d+[-:]\d+',
            r'GB/T?\s*\d+',
        ]
        for pattern in patterns:
            match = re.search(pattern, title, re.IGNORECASE)
            if match:
                return match.group(0)
        return None

    def delete_document(self, doc_id: int):
        doc = self.db.query(Document).filter(Document.id == doc_id).first()
        if not doc:
            return False
        self.vector_store.delete_document(str(doc_id))
        file_path = os.path.join(settings.UPLOAD_DIR, doc.filename)
        if os.path.exists(file_path):
            os.remove(file_path)
        self.db.delete(doc)
        self.db.commit()
        return True