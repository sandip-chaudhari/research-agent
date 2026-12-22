"""Index Documents: chunk each whole PDF, and give every chunk the pages it spans and the section it starts in."""

import glob
import os

from common.chunking import chunk
from common.store import Store
from search_docs.pdf import read_document

COLLECTION = "documents"


def build_index(store: Store, docs_dir: str) -> int:
    """Chunk, embed and store every PDF in docs_dir. Returns the number of chunks."""
    ids, texts, metadatas = [], [], []
    for path in sorted(glob.glob(os.path.join(docs_dir, "*.pdf"))):
        file = os.path.basename(path)
        document = read_document(path)
        for n, piece in enumerate(chunk(document.text)):
            if not piece.text.strip():
                continue
            ids.append(f"{file}-{n}")
            texts.append(piece.text.strip())
            metadatas.append({"file": file,
                              "page_start": document.page_at(piece.start_index),
                              "page_end": document.page_at(max(piece.start_index, piece.end_index - 1)),
                              "section": document.heading_at(piece.start_index) or ""})
    store.replace(COLLECTION, ids, texts, metadatas)
    return len(texts)
