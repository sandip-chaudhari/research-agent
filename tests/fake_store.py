import re
import zlib

from common.store import Store


def bag_of_words(texts: list[str]) -> list[list[float]]:
    """A stand-in for OpenAI embeddings: texts sharing words point the same way, and no API is called."""
    vectors = []
    for text in texts:
        vector = [0.0] * 256
        for word in re.findall(r"[a-z0-9]+", text.lower()):
            vector[zlib.crc32(word.encode()) % 256] += 1.0
        vectors.append(vector)
    return vectors


def fake_store(tmp_path) -> Store:
    return Store(path=str(tmp_path / "vectordb"), embed=bag_of_words)
