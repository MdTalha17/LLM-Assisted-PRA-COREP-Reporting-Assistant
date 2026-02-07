from dataclasses import dataclass
from typing import List, Dict, Any


@dataclass
class Chunk:
    id: str
    source: str
    page: int
    start_char: int
    end_char: int
    text: str


def chunk_text(
    pages: List[str],
    source: str,
    max_chars: int = 1200,
    overlap: int = 200,
) -> List[Chunk]:
    """
    Simple character-based chunking with overlap across page-level strings.
    """
    chunks: List[Chunk] = []
    for page_idx, page_text in enumerate(pages):
        start = 0
        while start < len(page_text):
            end = min(len(page_text), start + max_chars)
            text = page_text[start:end]
            if text.strip():
                chunk_id = f"{source}_p{page_idx+1}_{start}_{end}"
                chunks.append(
                    Chunk(
                        id=chunk_id,
                        source=source,
                        page=page_idx + 1,
                        start_char=start,
                        end_char=end,
                        text=text,
                    )
                )
            if end == len(page_text):
                break
            start = end - overlap
    return chunks


def chunks_to_dicts(chunks: List[Chunk]) -> List[Dict[str, Any]]:
    return [c.__dict__ for c in chunks]

