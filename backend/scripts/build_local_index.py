import os
import glob
import shutil
import logging
from dotenv import load_dotenv

load_dotenv(override=True)

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from backend.src.services.ocr_service import OCRService

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("local-indexer")

DATA_DIR = "backend/data"
INDEX_DIR = "local_index"


def build_index():
    pdfs = glob.glob(os.path.join(DATA_DIR, "*.pdf"))
    if not pdfs:
        logger.warning(f"No PDFs found in {DATA_DIR}")
        return

    logger.info(f"Found {len(pdfs)} PDFs: {[os.path.basename(p) for p in pdfs]}")

    ocr_svc = OCRService()
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    all_splits = []

    for pdf in pdfs:
        logger.info(f"Loading {os.path.basename(pdf)}")
        if ocr_svc.is_pdf_scanned(pdf):
            logger.info("  → scanned PDF, using Tesseract OCR")
            from langchain_core.documents import Document
            text = ocr_svc.extract_text_from_pdf(pdf)
            docs = [Document(page_content=text, metadata={"source": os.path.basename(pdf)})]
        else:
            docs = PyPDFLoader(pdf).load()

        splits = splitter.split_documents(docs)
        for s in splits:
            s.metadata["source"] = os.path.basename(pdf)
        all_splits.extend(splits)
        logger.info(f"  → {len(splits)} chunks")

    logger.info(f"Embedding {len(all_splits)} chunks locally (all-MiniLM-L6-v2)...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    if os.path.exists(INDEX_DIR):
        shutil.rmtree(INDEX_DIR)

    Chroma.from_documents(
        documents=all_splits,
        embedding=embeddings,
        persist_directory=INDEX_DIR,
    )
    logger.info(f"✅ Local index built at ./{INDEX_DIR} ({len(all_splits)} chunks)")


if __name__ == "__main__":
    build_index()