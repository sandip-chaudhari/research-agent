"""Build the search index: chunk, embed and store the Documents and Video transcripts in data/vectordb.

    python index.py                  # both
    python index.py docs             # just the Documents
    python index.py videos           # just the Videos
    python index.py --stats [docs|videos]
                                     # only chunk and report chunk sizes: no embedding, no OpenAI key, index untouched

Run it again whenever data/docs or data/videos changes; each run replaces what was indexed before.
To tune THRESHOLD or CHUNK_SIZE in common/chunking.py, check the sizes with --stats before re-indexing.
"""

import os
import statistics
import sys

from dotenv import load_dotenv

import search_docs
import search_videos
from common.chunking import IndexedChunk
from common.store import Store

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = {"docs": (search_docs, os.path.join(HERE, "data", "docs")),
           "videos": (search_videos, os.path.join(HERE, "data", "videos"))}


def describe(target: str, chunks: list[IndexedChunk]) -> str:
    """One line: how many chunks, and their size in the chunker's tokens."""
    if not chunks:
        return f"{target}: 0 chunks"
    tokens = [c.tokens for c in chunks]
    return (f"{target}: {len(chunks)} chunks, tokens per chunk mean {statistics.mean(tokens):.0f}, "
            f"median {statistics.median(tokens):.0f}, max {max(tokens)}")


if __name__ == "__main__":
    args = sys.argv[1:]
    stats_only = "--stats" in args
    targets = [a for a in args if a != "--stats"] or list(SOURCES)
    if unknown := [t for t in targets if t not in SOURCES]:
        sys.exit(f"Unknown target {unknown}; use docs, videos or --stats.")
    if stats_only:
        for target in targets:
            module, folder = SOURCES[target]
            print(describe(target, module.read_chunks(folder)))
        sys.exit()

    load_dotenv()
    if not os.environ.get("OPENAI_API_KEY"):
        sys.exit("Set OPENAI_API_KEY in .env: the chunks are embedded with OpenAI.")
    store = Store()
    for target in targets:
        module, folder = SOURCES[target]
        print(describe(target, module.build_index(store, folder)))
