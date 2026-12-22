"""Read a YouTube auto-caption .srt file into Lines: each caption line once, with the second it starts.

YouTube's rolling captions show two lines at a time. Every cue holds the previous line, a CRLF, then the
new line; a 10 ms cue in between holds the previous line and a blank. So the new Line is always the text
after the last CRLF, and a cue whose text there is blank adds nothing.
"""

import re
from dataclasses import dataclass

TIME = re.compile(r"(\d+):(\d+):(\d+),(\d+) -->")


@dataclass(frozen=True)
class Line:
    start: float  # seconds from the start of the Video
    text: str     # word for word as captioned


def read_lines(path: str) -> list[Line]:
    lines = []
    with open(path, encoding="utf-8", newline="") as file:  # newline="": keep the CRLF that marks the new line
        captions = file.read()
    for cue in captions.split("\n\n"):
        rows = cue.split("\n", 2)
        if len(rows) < 3 or not (time := TIME.match(rows[1])):
            continue
        text = rows[2].split("\r\n")[-1].strip()
        if text:
            h, m, s, ms = map(int, time.groups())
            lines.append(Line(start=round(h * 3600 + m * 60 + s + ms / 1000, 3), text=text))
    return lines
