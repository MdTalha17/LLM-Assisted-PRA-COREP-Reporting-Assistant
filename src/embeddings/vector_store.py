from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Tuple

import json
import numpy as np
from sklearn.neighbors import NearestNeighbors

from src.utils.logger import logger


@dataclass
class VectorStore:
    """
    Lightweight in-memory vector store backed by sklearn NearestNeighbors.
    Persisted as a JSON file with embeddings stored as nested lists.
    """

    path: Path
    n_neighbors: int = 10

    def __post_init__(self) -> None:
        self._embeddings: np.ndarray | None = None
        self._metadatas: List[Dict[str, Any]] = []
        self._nn: NearestNeighbors | None = None

        if self.path.exists():
            self._load()

    # ------------------------------------------------------------------ #
    # Persistence
    # ------------------------------------------------------------------ #
    def _load(self) -> None:
        logger.info("Loading vector store from %s", self.path)
        with self.path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        vectors = np.array(data.get("embeddings", []), dtype="float32")
        self._embeddings = vectors
        self._metadatas = data.get("metadatas", [])
        if vectors.size:
            self._fit()

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        embeddings = self._embeddings.tolist() if self._embeddings is not None else []
        with self.path.open("w", encoding="utf-8") as f:
            json.dump(
                {"embeddings": embeddings, "metadatas": self._metadatas},
                f,
                ensure_ascii=False,
                indent=2,
            )
        logger.info("Saved vector store with %d vectors to %s", len(self._metadatas), self.path)

    # ------------------------------------------------------------------ #
    # Index building / querying
    # ------------------------------------------------------------------ #
    def _fit(self) -> None:
        if self._embeddings is None or not self._embeddings.size:
            self._nn = None
            return
        self._nn = NearestNeighbors(
            n_neighbors=min(self.n_neighbors, len(self._embeddings)),
            metric="cosine",
        )
        self._nn.fit(self._embeddings)

    def add(self, embeddings: np.ndarray, metadatas: List[Dict[str, Any]]) -> None:
        if embeddings.shape[0] != len(metadatas):
            raise ValueError("Embeddings and metadatas length mismatch")

        if self._embeddings is None or not self._embeddings.size:
            self._embeddings = embeddings
        else:
            self._embeddings = np.vstack([self._embeddings, embeddings])
        self._metadatas.extend(metadatas)
        self._fit()

    def search(self, query_embedding: np.ndarray, k: int = 5) -> List[Tuple[float, Dict[str, Any]]]:
        if self._nn is None or self._embeddings is None or not self._embeddings.size:
            logger.warning("Vector store is empty, returning no results.")
            return []
        k = min(k, len(self._embeddings))
        distances, indices = self._nn.kneighbors(query_embedding.reshape(1, -1), n_neighbors=k)
        results: List[Tuple[float, Dict[str, Any]]] = []
        for dist, idx in zip(distances[0], indices[0]):
            metadata = self._metadatas[int(idx)]
            results.append((float(dist), metadata))
        return results

