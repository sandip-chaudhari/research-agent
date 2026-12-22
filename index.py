"""Build the search index: chunk, embed and store the Documents and Video transcripts in data/vectordb.

    python index.py            # both
    python index.py docs       # just the Documents
    python index.py videos     # just the Videos

Run it again whenever data/docs or data/videos changes; each run replaces what was indexed before.
"""

import os
import sys

from dotenv import load_dotenv

import search_docs
import search_videos
from common.store import Store

HERE = os.path.dirname(os.path.abspath(__file__))

if __name__ == "__main__":
    load_dotenv()
    if not os.environ.get("OPENAI_API_KEY"):
        sys.exit("Set OPENAI_API_KEY in .env: the chunks are embedded with OpenAI.")
    targets = sys.argv[1:] or ["docs", "videos"]
    store = Store()
    if "docs" in targets:
        print(f"documents: {search_docs.build_index(store, os.path.join(HERE, 'data', 'docs'))} chunks")
    if "videos" in targets:
        print(f"videos: {search_videos.build_index(store, os.path.join(HERE, 'data', 'videos'))} chunks")
