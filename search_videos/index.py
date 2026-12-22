"""Index Video transcripts: one chunk of whole Lines at a time, each Line keeping the second it starts."""

import glob
import json
import os
import re

from common.chunking import chunk
from common.store import Store
from search_videos.srt import read_lines

COLLECTION = "videos"
# "<title> [<YouTube id>].en-orig.srt", as yt-dlp names them
FILE_NAME = re.compile(r"^(?P<title>.*) \[(?P<id>[\w-]{11})\]")


def build_index(store: Store, videos_dir: str) -> int:
    """Chunk, embed and store every .srt transcript in videos_dir. Returns the number of chunks."""
    ids, texts, metadatas = [], [], []
    for path in sorted(glob.glob(os.path.join(videos_dir, "*.srt"))):
        name = FILE_NAME.match(os.path.basename(path))
        if not name:
            continue
        lines = read_lines(path)
        offsets, offset = [], 0
        for line in lines:
            offsets.append(offset)
            offset += len(line.text) + 1  # the "\n" joining Lines
        for n, piece in enumerate(chunk("\n".join(line.text for line in lines), delim="\n")):
            starts = [line.start for line, start_offset in zip(lines, offsets)
                      if piece.start_index <= start_offset < piece.end_index]
            ids.append(f"{name['id']}-{n}")
            texts.append(piece.text)
            metadatas.append({"title": name["title"], "video_id": name["id"], "start": starts[0],
                              "line_starts": json.dumps(starts)})
    store.replace(COLLECTION, ids, texts, metadatas)
    return len(texts)
