"""Index Video transcripts: one chunk of whole Lines at a time, each Line keeping the second it starts.

Captions break mid-sentence, so where a transcript is punctuated its Lines are rejoined into sentences first.
"""

import glob
import json
import os
import re

from chonkie import Chunk

from common.chunking import IndexedChunk, chunk
from common.store import Store
from search_videos.srt import join_sentences, read_lines

COLLECTION = "videos"
MIN_TOKENS = 150  # captions are choppy: the semantic chunker alone leaves chunks of 5-10 tokens, too little to answer from
# "<title> [<YouTube id>].en-orig.srt", as yt-dlp names them
FILE_NAME = re.compile(r"^(?P<title>.*) \[(?P<id>[\w-]{11})\]")


def build_index(store: Store, videos_dir: str) -> list[IndexedChunk]:
    """Chunk, embed and store every .srt transcript in videos_dir. Returns the chunks stored."""
    chunks = read_chunks(videos_dir)
    store.replace(COLLECTION, [c.id for c in chunks], [c.text for c in chunks], [c.metadata for c in chunks])
    return chunks


def read_chunks(videos_dir: str) -> list[IndexedChunk]:
    """Chunk every .srt transcript in videos_dir, without embedding: whole Lines, each keeping its second."""
    chunks = []
    for path in sorted(glob.glob(os.path.join(videos_dir, "*.srt"))):
        name = FILE_NAME.match(os.path.basename(path))
        if not name:
            continue
        lines = join_sentences(read_lines(path))
        offsets, offset = [], 0
        for line in lines:
            offsets.append(offset)
            offset += len(line.text) + 1  # the "\n" joining Lines
        for n, pieces in enumerate(merge_small(chunk("\n".join(line.text for line in lines), delim="\n"))):
            starts = [line.start for line, start_offset in zip(lines, offsets)
                      if pieces[0].start_index <= start_offset < pieces[-1].end_index]
            chunks.append(IndexedChunk(
                id=f"{name['id']}-{n}", text="".join(p.text for p in pieces), tokens=sum(p.token_count for p in pieces),
                metadata={"title": name["title"], "video_id": name["id"], "start": starts[0],
                          "line_starts": json.dumps(starts)}))
    return chunks


def merge_small(pieces: list[Chunk]) -> list[list[Chunk]]:
    """Group neighbouring pieces, in order, until each group holds at least MIN_TOKENS."""
    groups: list[list[Chunk]] = []
    for piece in pieces:
        if groups and sum(p.token_count for p in groups[-1]) < MIN_TOKENS:
            groups[-1].append(piece)
        else:
            groups.append([piece])
    if len(groups) > 1 and sum(p.token_count for p in groups[-1]) < MIN_TOKENS:
        ending = groups.pop()  # a short ending joins the chunk before it
        groups[-1].extend(ending)
    return groups
