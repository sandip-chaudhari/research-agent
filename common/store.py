"""The vector store: Chroma on disk in data/vectordb, with OpenAI embeddings.

Each Source kind has its own collection ("documents", "videos"). Indexing replaces a collection whole,
so rebuilding never leaves stale chunks behind.
"""

import os
from collections.abc import Callable

import chromadb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT, "data", "vectordb")
EMBEDDING_MODEL = "text-embedding-3-small"
BATCH = 64  # chunks per embedding request, well under OpenAI's per-request token limit

Embed = Callable[[list[str]], list[list[float]]]


def openai_embed(texts: list[str]) -> list[list[float]]:
    from openai import OpenAI

    response = OpenAI().embeddings.create(model=EMBEDDING_MODEL, input=texts)
    return [item.embedding for item in response.data]


class Store:
    def __init__(self, path: str = DB_PATH, embed: Embed = openai_embed):
        self.client = chromadb.PersistentClient(path=path)
        self.embed = embed

    def _has(self, name: str) -> bool:
        return name in [c.name for c in self.client.list_collections()]

    def replace(self, name: str, ids: list[str], texts: list[str], metadatas: list[dict]) -> None:
        """Make the collection hold exactly these chunks."""
        if self._has(name):
            self.client.delete_collection(name)
        collection = self.client.create_collection(name, embedding_function=None, configuration={"hnsw": {"space": "cosine"}})
        for i in range(0, len(texts), BATCH):
            batch = slice(i, i + BATCH)
            collection.add(ids=ids[batch], documents=texts[batch], metadatas=metadatas[batch],
                           embeddings=self.embed(texts[batch]))

    def query(self, name: str, text: str, k: int) -> list[tuple[str, dict]]:
        """The k chunks nearest to text, best first, as (chunk text, metadata). Empty if nothing is indexed."""
        if not self._has(name):
            return []
        collection = self.client.get_collection(name, embedding_function=None)
        if collection.count() == 0:
            return []
        hits = collection.query(query_embeddings=self.embed([text]), n_results=min(k, collection.count()))
        return list(zip(hits["documents"][0], hits["metadatas"][0]))


_default: Store | None = None


def default_store() -> Store:
    """The store in data/vectordb, opened on first use so importing the agent touches nothing."""
    global _default
    if _default is None:
        _default = Store()
    return _default
