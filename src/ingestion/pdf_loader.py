from pathlib import Path
from typing import List

from pypdf import PdfReader

from src.utils.logger import logger


def load_pdf_text(pdf_path: Path) -> List[str]:
    """
    Load a PDF and return a list of page-level texts.

    Each element in the returned list corresponds to the text content of a page.
    """
    if not pdf_path.exists():
        logger.warning("PDF file does not exist: %s", pdf_path)
        return []

    logger.info("Loading PDF: %s", pdf_path)
    reader = PdfReader(str(pdf_path))
    pages_text: List[str] = []

    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        pages_text.append(text)
        logger.debug("Extracted page %d with %d characters", i + 1, len(text))

    logger.info("Loaded %d pages from %s", len(pages_text), pdf_path)
    return pages_text

