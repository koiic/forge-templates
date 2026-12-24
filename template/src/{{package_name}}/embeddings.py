"""Turns text into vectors with a small model that runs on the CPU, with no API key.

Changing the model means changing DIMENSIONS, adding a migration and embedding every document again.
"""

import os
from functools import cache
from pathlib import Path

from fastembed import TextEmbedding
from starlette.concurrency import run_in_threadpool

MODEL = "BAAI/bge-small-en-v1.5"  # English only
DIMENSIONS = 384


@cache
def load_model() -> TextEmbedding:
    """Load the model, downloading it (about 70 MB) the first time."""
    default = Path.home() / ".cache" / "fastembed"
    return TextEmbedding(MODEL, cache_dir=os.environ.get("FASTEMBED_CACHE_PATH", str(default)))


async def embed_passages(texts: list[str]) -> list[list[float]]:
    def embed() -> list[list[float]]:
        return [vector.tolist() for vector in load_model().embed(texts)]

    return await run_in_threadpool(embed)


async def embed_query(text: str) -> list[float]:
    def embed() -> list[float]:
        return next(iter(load_model().query_embed(text))).tolist()

    return await run_in_threadpool(embed)


if __name__ == "__main__":
    load_model()  # Lets the Docker build download the model ahead of time.
