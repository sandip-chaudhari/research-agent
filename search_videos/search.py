"""Search the Video transcripts. Every Line comes back with its Moment: the time and a link opening at that second."""

import json

from common.store import Store, default_store
from search_videos.index import COLLECTION

TOP_K = 3


def clock(seconds: float) -> str:
    s = int(seconds)
    return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60:02d}:{s % 60:02d}"


def search_videos(query: str, store: Store | None = None) -> str:
    """Search what was said in the user's videos. Returns the video, the start time, a link to that moment and the exact words."""
    hits = (store or default_store()).query(COLLECTION, query, TOP_K)
    if not hits:
        return "No video moments found."
    blocks = []
    for text, meta in hits:
        link = f"https://youtu.be/{meta['video_id']}?t="
        lines = [line for line in text.split("\n") if line]
        starts = json.loads(meta["line_starts"])
        said = "\n".join(f"[{clock(start)}]({link}{int(start)}) {line}" for start, line in zip(starts, lines))
        blocks.append(f"Video: {meta['title']}\nStarts at {clock(meta['start'])}: {link}{int(meta['start'])}\n{said}")
    return "\n\n".join(blocks)
