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
    """Search what was said in the Engineer's Videos: tutorials that walk through Isaac Sim and Isaac Lab scripts,
    source files, settings and robot setup step by step. Use it for any question on how to do something, what a
    script or source file does, or why a step is needed or failed, before searching the web.

    Returns the Video, then every Line said, each with its time and a link that opens the Video at that second
    (its Moment). Captions mishear words ("little robot" for "LeRobot"): that is normal and needs no checking elsewhere.
    When the Lines answer the question, answer from them alone, without a web search to confirm or add code.

    Quoting: copy words from inside one Line, character for character, stopping where that Line stops even
    mid-sentence, and put that Line's link after the closing quotation mark. Inside the quotation marks never put the [time], "...", words from two Lines, or a
    word or punctuation mark you added, dropped or corrected. Use quotation marks for nothing else.
    Write numbers as the Line does ("zero", not 0). The Lines hold speech, not code: explain what was said in words,
    and never write sample code of your own."""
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
