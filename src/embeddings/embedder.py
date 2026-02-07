from dataclasses import dataclass
from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer

from src.utils.config import embedding_config
from src.utils.logger import logger


@dataclass
class Embedder:
    model_name: str = embedding_config.model_name

    def __post_init__(self) -> None:
        logger.info("Loading embedding model: %s", self.model_name)
        self._model = SentenceTransformer(self.model_name)

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """
        Compute embeddings for a list of texts and return an (n, d) array.
        """
        if not texts:
            return np.zeros((0, 0), dtype="float32")
        vectors = self._model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
        return vectors.astype("float32")

    def embed_query(self, text: str) -> np.ndarray:
        return self.embed_texts([text])[0]

