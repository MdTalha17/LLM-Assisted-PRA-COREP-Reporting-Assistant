from dataclasses import dataclass
from typing import Literal, List, Dict, Any

from src.embeddings.embedder import Embedder
from src.embeddings.vector_store import VectorStore
from src.utils.config import embedding_config


Corpus = Literal["rulebook", "instructions"]


@dataclass
class RetrievalResult:
    distance: float
    metadata: Dict[str, Any]


@dataclass
class Retriever:
    embedder: Embedder

    def _get_store(self, corpus: Corpus) -> VectorStore:
        if corpus == "rulebook":
            path = embedding_config.rulebook_store
        else:
            path = embedding_config.instructions_store
        return VectorStore(path=path)

    def retrieve(
        self,
        query: str,
        corpus: Corpus,
        k: int = 5,
    ) -> List[RetrievalResult]:
        """
        Return top-k chunks from the requested corpus.
        """
        store = self._get_store(corpus)
        q_emb = self.embedder.embed_query(query)
        matches = store.search(q_emb, k=k)
        return [RetrievalResult(distance=d, metadata=m) for d, m in matches]

