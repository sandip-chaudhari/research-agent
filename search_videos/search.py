"""Search the Video transcripts. Every Line comes back with its Moment: the time and a link opening at that second."""

import json

from common.formats import NO_MOMENTS
from common.store import Store, default_store
from search_videos.index import COLLECTION

TOP_K = 3


def clock(seconds: float) -> str:
    s = int(seconds)
    return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60:02d}:{s % 60:02d}"


def search_videos(query: str, store: Store | None = None) -> str:
    """Search what was said in the Engineer's Videos. Returns the Video, then every Line said, each with its time
    and a link that opens the Video at that second (its Moment)."""
    hits = (store or default_store()).query(COLLECTION, query, TOP_K)
    if not hits:
        return NO_MOMENTS
    blocks = []
    for text, meta in hits:
        link = f"https://youtu.be/{meta['video_id']}?t="
        lines = [line for line in text.split("\n") if line]
        starts = json.loads(meta["line_starts"])
        said = "\n".join(f"[{clock(start)}]({link}{int(start)}) {line}" for start, line in zip(starts, lines))
        blocks.append(f"Video: {meta['title']}\nStarts at {clock(meta['start'])}: {link}{int(meta['start'])}\n{said}")
    return "\n\n".join(blocks)
