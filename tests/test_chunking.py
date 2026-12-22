from common.chunking import CHUNK_SIZE, chunk
from search_videos.srt import read_lines

LONGEST_TRANSCRIPT = "data/videos/How to Train a Policy in NVIDIA Isaac Lab (feat. Mobina) [oGczfNwR-Uw].en-orig.srt"


def test_chunks_cover_the_whole_text_in_order_and_stay_within_the_size():
    lines = [line.text for line in read_lines(LONGEST_TRANSCRIPT)]
    text = "\n".join(lines)

    chunks = chunk(text, delim="\n")

    assert len(chunks) > 1
    assert "".join(c.text for c in chunks) == text
    assert all(c.token_count <= CHUNK_SIZE for c in chunks)


def test_with_newline_as_the_delimiter_no_line_is_split_across_chunks():
    lines = [line.text for line in read_lines(LONGEST_TRANSCRIPT)]

    chunks = chunk("\n".join(lines), delim="\n")

    pieces = [piece for c in chunks for piece in c.text.split("\n") if piece]
    assert pieces == lines
