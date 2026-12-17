import os
import glob
import shutil
import logging
import time
from dotenv import load_dotenv

load_dotenv(override=True)

import logfire

# Configure Logfire once for standalone script runs
logfire.configure(
    service_name="brand-guardian-indexer",
    send_to_logfire="if-token-present",  # console-only if LOGFIRE_TOKEN is unset
    inspect_arguments=False,
)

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
    with logfire.span("build_local_index"):
        start = time.time()

        pdfs = glob.glob(os.path.join(DATA_DIR, "*.pdf"))
        if not pdfs:
            logger.warning(f"No PDFs found in {DATA_DIR}")
            logfire.warning("No PDFs found", data_dir=DATA_DIR)
            return

        logger.info(f"Found {len(pdfs)} PDFs: {[os.path.basename(p) for p in pdfs]}")
        logfire.info(
            "PDFs discovered",
            count=len(pdfs),
            files=[os.path.basename(p) for p in pdfs],
        )

        ocr_svc = OCRService()
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        all_splits = []

        for pdf in pdfs:
            name = os.path.basename(pdf)
            with logfire.span("index_pdf", pdf=name):
                logger.info(f"Loading {name}")
                if ocr_svc.is_pdf_scanned(pdf):
                    logger.info("  → scanned PDF, using Tesseract OCR")
                    logfire.info("PDF detected as scanned", pdf=name)
                    from langchain_core.documents import Document
                    text = ocr_svc.extract_text_from_pdf(pdf)
                    docs = [Document(page_content=text, metadata={"source": name})]
                else:
                    docs = PyPDFLoader(pdf).load()

                splits = splitter.split_documents(docs)
                for s in splits:
                    s.metadata["source"] = name
                all_splits.extend(splits)
                logger.info(f"  → {len(splits)} chunks")
                logfire.info("PDF chunked", pdf=name, chunks=len(splits))

        logger.info(f"Embedding {len(all_splits)} chunks locally (all-MiniLM-L6-v2)...")
        logfire.info(
            "Embedding chunks",
            total_chunks=len(all_splits),
            model="all-MiniLM-L6-v2",
        )

        with logfire.span("embed_and_persist", model="all-MiniLM-L6-v2"):
            embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

            if os.path.exists(INDEX_DIR):
                shutil.rmtree(INDEX_DIR)

            Chroma.from_documents(
                documents=all_splits,
                embedding=embeddings,
                persist_directory=INDEX_DIR,
            )

        elapsed = round(time.time() - start, 2)
        logger.info(f"✅ Local index built at ./{INDEX_DIR} ({len(all_splits)} chunks)")
        logfire.info(
            "Local index build complete",
            index_dir=INDEX_DIR,
            chunks=len(all_splits),
            elapsed_s=elapsed,
        )


if __name__ == "__main__":
    build_index()