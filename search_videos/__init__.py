"""Video search: index transcripts with the second each Line starts, then find the Moments that answer a question."""

from search_videos.index import build_index
from search_videos.search import search_videos

__all__ = ["build_index", "search_videos"]
