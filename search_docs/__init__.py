"""Document search: index the PDFs by page and section, then find the Passages that answer a question."""

from search_docs.index import build_index
from search_docs.search import search_docs

__all__ = ["build_index", "search_docs"]
