"""Index Documents: chunk each whole PDF, and give every chunk the pages it spans and the section it starts in."""

import glob
import os

from common.chunking import IndexedChunk, chunk
from common.store import Store
from search_docs.pdf import read_document

COLLECTION = "documents"


def build_index(store: Store, docs_dir: str) -> list[IndexedChunk]:
    """Chunk, embed and store every PDF in docs_dir. Returns the chunks stored."""
    chunks = read_chunks(docs_dir)
    store.replace(COLLECTION, [c.id for c in chunks], [c.text for c in chunks], [c.metadata for c in chunks])
    return chunks


def read_chunks(docs_dir: str) -> list[IndexedChunk]:
    """Chunk every PDF in docs_dir, without embedding: each chunk with the pages it spans and its section."""
    chunks = []
    for path in sorted(glob.glob(os.path.join(docs_dir, "*.pdf"))):
        file = os.path.basename(path)
        document = read_document(path)
        for n, piece in enumerate(chunk(document.text)):
            if not piece.text.strip():
                continue
            chunks.append(IndexedChunk(
                id=f"{file}-{n}", text=piece.text.strip(), tokens=piece.token_count,
                metadata={"file": file,
                          "page_start": document.page_at(piece.start_index),
                          "page_end": document.page_at(max(piece.start_index, piece.end_index - 1)),
                          "section": document.heading_at(piece.start_index) or ""}))
    return chunks
