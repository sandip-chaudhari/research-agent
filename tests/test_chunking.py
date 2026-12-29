from common.chunking import CHUNK_SIZE, chunk

TOPICS = [
    "the robot arm joint {n} is calibrated against the encoder before every training run",
    "we bake bread {n} with flour, water and salt, then let the dough rise overnight",
    "the football match {n} went to penalties after a goalless extra time in the rain",
    "stock prices {n} fell sharply when the central bank raised interest rates again",
]
# Caption-like Lines: four unrelated topics in turn, long enough together to need several chunks.
LINES = [TOPICS[(n // 40) % len(TOPICS)].format(n=n) for n in range(480)]


def test_chunks_cover_the_whole_text_in_order_and_stay_within_the_size():
    text = "\n".join(LINES)

    chunks = chunk(text, delim="\n")

    assert len(chunks) > 1
    assert "".join(c.text for c in chunks) == text
    assert all(c.token_count <= CHUNK_SIZE for c in chunks)


def test_with_newline_as_the_delimiter_no_line_is_split_across_chunks():
    chunks = chunk("\n".join(LINES), delim="\n")

    pieces = [piece for c in chunks for piece in c.text.split("\n") if piece]
    assert pieces == LINES
