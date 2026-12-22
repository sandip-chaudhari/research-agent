"""Search the Documents. Every Passage comes back with its file, its page(s) and its section when known."""

from common.formats import NO_PASSAGES, passage_citation
from common.store import Store, default_store
from search_docs.index import COLLECTION

TOP_K = 5


def cite(meta: dict) -> str:
    section = f', section "{meta["section"]}"' if meta["section"] else ""
    return passage_citation(meta["file"], meta["page_start"], meta["page_end"]) + section


def search_docs(query: str, store: Store | None = None) -> str:
    """Search the Engineer's Documents (research papers). Returns the 5 best Passages, each with its file name,
    page(s) and section."""
    hits = (store or default_store()).query(COLLECTION, query, TOP_K)
    if not hits:
        return NO_PASSAGES
    return "\n\n".join(f"[{n}] {cite(meta)}\n{text}" for n, (text, meta) in enumerate(hits, start=1))
