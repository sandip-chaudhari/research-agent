"""Search the Documents. Every Passage comes back with its file, its page(s) and its section when known."""

from common.store import Store, default_store
from search_docs.index import COLLECTION

TOP_K = 5


def cite(meta: dict) -> str:
    start, end = meta["page_start"], meta["page_end"]
    pages = f"page {start}" if start == end else f"pages {start}-{end}"
    section = f', section "{meta["section"]}"' if meta["section"] else ""
    return f"{meta['file']}, {pages}{section}"


def search_docs(query: str, store: Store | None = None) -> str:
    """Search the user's documents. Returns the best passages, each with its file name, page and section."""
    hits = (store or default_store()).query(COLLECTION, query, TOP_K)
    if not hits:
        return "No passages found."
    return "\n\n".join(f"[{n}] {cite(meta)}\n{text}" for n, (text, meta) in enumerate(hits, start=1))
