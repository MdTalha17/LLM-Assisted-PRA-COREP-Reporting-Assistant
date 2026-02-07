import re
from typing import List


WHITESPACE_RE = re.compile(r"\s+")


def clean_text(text: str) -> str:
    """
    Lightweight normalisation for regulatory text.
    - Collapse whitespace
    - Strip leading/trailing spaces
    """
    text = WHITESPACE_RE.sub(" ", text)
    return text.strip()


def clean_pages(pages: List[str]) -> List[str]:
    return [clean_text(p) for p in pages]

