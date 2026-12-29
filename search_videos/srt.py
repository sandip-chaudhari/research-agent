"""Read a YouTube auto-caption .srt file into Lines: each caption line once, with the second it starts.

YouTube's rolling captions show two lines at a time. Every cue holds the previous line, a CRLF, then the
new line; a 10 ms cue in between holds the previous line and a blank. So a cue's new Line is the text that
the cue before it did not show, and a cue with no such text adds nothing.
"""

import re
from dataclasses import dataclass

TIME = re.compile(r"(\d+):(\d+):(\d+),(\d+) -->")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


@dataclass(frozen=True)
class Line:
    start: float  # seconds from the start of the Video
    text: str     # word for word as captioned


# def read_lines(path: str) -> list[Line]:
#     lines = []
#     with open(path, encoding="utf-8", newline="") as file:  # newline="": keep the CRLF that marks the new line
#         captions = file.read()
#     for cue in captions.split("\n\n"):
#         rows = cue.split("\n", 2)
#         if len(rows) < 3 or not (time := TIME.match(rows[1])):
#             continue
#         text = rows[2].split("\r\n")[-1].strip()
#         if text:
#             h, m, s, ms = map(int, time.groups())
#             lines.append(Line(start=round(h * 3600 + m * 60 + s + ms / 1000, 3), text=text))
#     return lines

def read_lines(srt_path: str) -> list[Line]:
    with open(srt_path, encoding='utf-8', newline='') as f:  # newline='': a CRLF must not look like the blank line between cues
        blocks = f.read().strip().split('\n\n')

    previous = []
    output = []

    for block in blocks:
        lines = block.splitlines()
        if len(lines) < 3 or not (time := TIME.match(lines[1])):
            continue

        text_lines = [re.sub(r'<[^>]+>', '', l).strip() for l in lines[2:]]

        # Keep only lines the previous cue did not show
        new_text = [t for t in text_lines if t and t not in previous]
        previous = text_lines

        if new_text:
            h, m, s, ms = map(int, time.groups())
            output.append(Line(start=round(h * 3600 + m * 60 + s + ms / 1000, 3), text=' '.join(new_text)))

    return output


def join_sentences(lines: list[Line]) -> list[Line]:
    """Rejoin caption Lines into whole sentences, word for word, each starting when its first caption does.
    A transcript without punctuation has no sentences to find, so its caption Lines stay as they are."""
    if not any(line.text.endswith((".", "!", "?")) or SENTENCE_END.search(line.text) for line in lines):
        return lines
    sentences: list[Line] = []
    ended = True
    for line in lines:
        for part in SENTENCE_END.split(line.text):
            if ended:
                sentences.append(Line(start=line.start, text=part))
            else:
                sentences[-1] = Line(start=sentences[-1].start, text=f"{sentences[-1].text} {part}")
            ended = part.endswith((".", "!", "?"))
    return sentences


# Example usage
# timestamped_text = read_lines("transcript.srt")
# print(timestamped_text)
