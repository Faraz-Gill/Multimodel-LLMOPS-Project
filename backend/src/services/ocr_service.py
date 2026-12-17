import os
import logging
import pytesseract
from PIL import Image
from pdf2image import convert_from_path
import logfire

logger = logging.getLogger("ocr-service")


class OCRService:
    """Extract text from images and scanned PDFs using Tesseract."""

    SUPPORTED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"}

    def extract_text_from_image(self, image_path: str) -> str:
        with logfire.span("ocr.extract_text_from_image", image_path=image_path):
            if not os.path.exists(image_path):
                logfire.error(f"Image not found: {image_path}")
                raise FileNotFoundError(f"Image not found: {image_path}")
            try:
                with Image.open(image_path) as img:
                    text = pytesseract.image_to_string(img)
                logger.info(f"OCR extracted {len(text)} chars from {image_path}")
                logfire.info(
                    "OCR image complete",
                    chars=len(text),
                    preview=text[:120],
                )
                return text.strip()
            except Exception as e:
                logfire.error(f"OCR image failed: {e}")
                raise

    def extract_text_from_pdf(self, pdf_path: str, dpi: int = 300) -> str:
        with logfire.span("ocr.extract_text_from_pdf", pdf_path=pdf_path, dpi=dpi):
            if not os.path.exists(pdf_path):
                logfire.error(f"PDF not found: {pdf_path}")
                raise FileNotFoundError(f"PDF not found: {pdf_path}")
            try:
                pages = convert_from_path(pdf_path, dpi=dpi)
                out = []
                for i, page in enumerate(pages, 1):
                    t = pytesseract.image_to_string(page)
                    out.append(t)
                    logger.info(f"OCR page {i}/{len(pages)}: {len(t)} chars")
                    logfire.info(
                        f"OCR page {i}/{len(pages)}",
                        page=i,
                        total_pages=len(pages),
                        chars=len(t),
                    )
                full_text = "\n".join(out).strip()
                logfire.info(
                    "OCR PDF complete",
                    pages=len(pages),
                    total_chars=len(full_text),
                )
                return full_text
            except Exception as e:
                logfire.error(f"OCR PDF failed: {e}")
                raise

    def is_pdf_scanned(self, pdf_path: str, sample_pages: int = 2) -> bool:
        with logfire.span("ocr.is_pdf_scanned", pdf_path=pdf_path):
            try:
                from pypdf import PdfReader
                reader = PdfReader(pdf_path)
                chars = sum(
                    len((p.extract_text() or "").strip())
                    for p in reader.pages[:sample_pages]
                )
                scanned = chars < 50
                logfire.info(
                    "Scanned-PDF heuristic",
                    sampled_chars=chars,
                    is_scanned=scanned,
                )
                return scanned
            except Exception as e:
                logfire.warning(f"is_pdf_scanned fallback (assume scanned): {e}")
                return True