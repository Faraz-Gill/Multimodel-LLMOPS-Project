import os
import logging
import pytesseract
from PIL import Image
from pdf2image import convert_from_path

logger = logging.getLogger("ocr-service")


class OCRService:
    """Extract text from images and scanned PDFs using Tesseract."""

    SUPPORTED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"}

    def extract_text_from_image(self, image_path: str) -> str:
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
        with Image.open(image_path) as img:
            text = pytesseract.image_to_string(img)
        logger.info(f"OCR extracted {len(text)} chars from {image_path}")
        return text.strip()

    def extract_text_from_pdf(self, pdf_path: str, dpi: int = 300) -> str:
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF not found: {pdf_path}")
        pages = convert_from_path(pdf_path, dpi=dpi)
        out = []
        for i, page in enumerate(pages, 1):
            t = pytesseract.image_to_string(page)
            out.append(t)
            logger.info(f"OCR page {i}/{len(pages)}: {len(t)} chars")
        return "\n".join(out).strip()

    def is_pdf_scanned(self, pdf_path: str, sample_pages: int = 2) -> bool:
        try:
            from pypdf import PdfReader
            reader = PdfReader(pdf_path)
            chars = sum(len((p.extract_text() or "").strip()) for p in reader.pages[:sample_pages])
            return chars < 50
        except Exception:
            return True