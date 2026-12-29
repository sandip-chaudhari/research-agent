"""The one chunking policy, shared by Documents and Videos.

Chonkie's semantic chunker groups neighbouring sentences while they stay similar (threshold 0.3) and starts
a new chunk when the topic shifts or the chunk would pass CHUNK_SIZE tokens. It finds those boundaries with
its own small local model (minishlab/potion-base-32M), which also counts the tokens; that model only decides
where chunks end. Search embeddings are made separately (see common/store.py).
"""

from dataclasses import dataclass

from chonkie import Chunk, Pipeline

CHUNK_SIZE = 1024
THRESHOLD = 0.3


@dataclass
class IndexedChunk:
    """One chunk as it goes into the search index, with its size in the chunker's tokens."""
    id: str
    text: str
    metadata: dict
    tokens: int


def chunk(text: str, delim: str | list[str] | None = None) -> list[Chunk]:
    """Split text into chunks whose texts, joined in order, give back the text exactly.

    delim: what ends a sentence. Default: Chonkie's (". ", "! ", "? ", newline). Transcripts pass "\\n",
    so that each caption Line is one sentence and never split across chunks.
    """
    if not text.strip():
        return []
    options = {"threshold": THRESHOLD, "chunk_size": CHUNK_SIZE}
    if delim is not None:
        options["delim"] = delim
    return Pipeline().chunk_with("semantic", **options).run(texts=text).chunks
