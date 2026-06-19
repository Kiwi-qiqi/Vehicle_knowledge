"""PDF 多引擎解析处理器"""
import os
import re
import fitz
import pdfplumber
from pathlib import Path
from typing import List, Dict, Optional

class PDFProcessor:
    """PDF 解析器，支持文本提取、表格提取、图片提取、章节检测"""

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.fitz_doc = fitz.open(file_path)
        self.page_count = len(self.fitz_doc)

    def extract_metadata(self) -> Dict:
        meta = self.fitz_doc.metadata
        return {
            "title": meta.get("title", ""),
            "author": meta.get("author", ""),
            "subject": meta.get("subject", ""),
            "page_count": self.page_count,
        }

    def extract_text_by_page(self) -> List[Dict]:
        pages = []
        for page_num in range(self.page_count):
            page = self.fitz_doc[page_num]
            text = page.get_text("text")
            pages.append({
                "page_number": page_num + 1,
                "text": text,
            })
        return pages

    def extract_tables(self) -> List[Dict]:
        tables = []
        with pdfplumber.open(self.file_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                page_tables = page.extract_tables()
                for t_idx, table in enumerate(page_tables):
                    if table and len(table) > 1:
                        cleaned = [[cell if cell else "" for cell in row] for row in table]
                        tables.append({
                            "page_number": page_num + 1,
                            "table_index": t_idx,
                            "rows": len(cleaned),
                            "cols": len(cleaned[0]) if cleaned else 0,
                            "data": cleaned,
                            "text_repr": self._table_to_text(cleaned),
                        })
        return tables

    def _table_to_text(self, table: List[List[str]]) -> str:
        if not table:
            return ""
        lines = []
        header = " | ".join(table[0])
        lines.append(f"[表格] 列: {header}")
        for row in table[1:]:
            lines.append(" | ".join(row))
        return "\n".join(lines)

    def extract_images(self, output_dir: str) -> List[Dict]:
        images = []
        os.makedirs(output_dir, exist_ok=True)
        base_name = Path(self.file_path).stem
        for page_num in range(self.page_count):
            page = self.fitz_doc[page_num]
            image_list = page.get_images(full=True)
            for img_idx, img in enumerate(image_list):
                xref = img[0]
                base_image = self.fitz_doc.extract_image(xref)
                image_bytes = base_image["image"]
                ext = base_image["ext"]
                img_filename = f"{base_name}_p{page_num+1}_img{img_idx+1}.{ext}"
                img_path = os.path.join(output_dir, img_filename)
                with open(img_path, "wb") as f:
                    f.write(image_bytes)
                images.append({
                    "page_number": page_num + 1,
                    "image_index": img_idx + 1,
                    "filename": img_filename,
                    "path": img_path,
                    "width": base_image.get("width", 0),
                    "height": base_image.get("height", 0),
                })
        return images

    def detect_sections(self) -> List[Dict]:
        sections = []
        current_section = None
        for page_num in range(self.page_count):
            page = self.fitz_doc[page_num]
            blocks = page.get_text("dict")["blocks"]
            for block in blocks:
                if "lines" not in block:
                    continue
                for line in block["lines"]:
                    for span in line["spans"]:
                        text = span["text"].strip()
                        font_size = span["size"]
                        section_match = re.match(
                            r'^(\d+(?:\.\d+)*)\s+(.+)$|^(Appendix\s+[A-Z]\d*)\s*(.+)?$|^(Annex\s+[A-Z])\s*(.+)?$',
                            text, re.IGNORECASE
                        )
                        is_section = bool(section_match and font_size >= 10)
                        section_level = 0
                        if section_match and section_match.group(1):
                            section_level = section_match.group(1).count(".")
                        elif section_match:
                            section_level = 1

                        if is_section:
                            if current_section:
                                sections.append(current_section)
                            current_section = {
                                "title": text,
                                "level": section_level,
                                "start_page": page_num + 1,
                                "end_page": page_num + 1,
                                "content": "",
                            }
                        elif current_section:
                            current_section["content"] += text + "\n"
                            current_section["end_page"] = page_num + 1
        if current_section:
            sections.append(current_section)
        return sections

    def close(self):
        self.fitz_doc.close()


class OCRProcessor:
    """图片 OCR 文字识别（使用 Tesseract 作为备选）"""

    @staticmethod
    def ocr_image(image_path: str) -> str:
        try:
            from PIL import Image
            import pytesseract
            img = Image.open(image_path)
            text = pytesseract.image_to_string(img, lang='eng')
            return text.strip()
        except ImportError:
            return ""
        except Exception as e:
            return f"[OCR Error: {e}]"

    @staticmethod
    def ocr_images_batch(image_paths: List[str]) -> List[Dict]:
        results = []
        for path in image_paths:
            text = OCRProcessor.ocr_image(path)
            if text:
                results.append({"path": path, "text": text})
        return results