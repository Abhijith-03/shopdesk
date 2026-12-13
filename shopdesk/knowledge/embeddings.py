"""Dense retrieval with a small local embedding model.

We use model2vec static embeddings (`minishlab/potion-base-8M`): about 30 MB, no PyTorch,
runs on CPU in milliseconds and needs little RAM. Quality is below a transformer encoder
such as bge-small, which is the trade-off P4's retrieval eval measures.

The model is downloaded once into data/models/ and loaded from disk after that.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np


def _local_dir(models_dir: Path, name: str) -> Path:
    return models_dir / name.replace("/", "__")


@lru_cache(maxsize=2)
def load_model(name: str, models_dir: Path):  # noqa: ANN201 - model2vec StaticModel
    """Load the embedding model, downloading it to `models_dir` the first time only."""
    from model2vec import StaticModel  # imported lazily: tests of BM25 do not need it

    local = _local_dir(models_dir, name)
    if not (local / "config.json").exists():
        local.mkdir(parents=True, exist_ok=True)
        StaticModel.from_pretrained(name, force_download=False).save_pretrained(str(local))
    return StaticModel.from_pretrained(str(local), force_download=False)


class EmbeddingIndex:
    """Cosine similarity between a query and a fixed list of texts."""

    def __init__(self, texts: list[str], model_name: str, models_dir: Path) -> None:
        self.model = load_model(model_name, models_dir)
        self.matrix = self._normalise(np.asarray(self.model.encode(texts), dtype=np.float32))

    @staticmethod
    def _normalise(m: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(m, axis=-1, keepdims=True)
        return m / np.where(norms == 0, 1, norms)

    def scores(self, query: str) -> list[float]:
        q = self._normalise(np.asarray(self.model.encode([query]), dtype=np.float32))[0]
        return (self.matrix @ q).tolist()
