"""The wording the searches return and check_status reads back. Change it here, and both sides follow."""

import re

NO_PASSAGES = "No passages found."
NO_MOMENTS = "No video moments found."
NO_WEB_PAGES = "No results found."
NOTHING_FOUND = (NO_PASSAGES, NO_MOMENTS, NO_WEB_PAGES)

# "dan25a.pdf, page 4" or "dan25a.pdf, pages 4-5": how a Passage names where it came from
PASSAGE_CITATION = re.compile(r"([\w.\-]+\.pdf), pages? (\d+)(?:-(\d+))?")


def passage_citation(file: str, page_start: int, page_end: int) -> str:
    pages = f"page {page_start}" if page_start == page_end else f"pages {page_start}-{page_end}"
    return f"{file}, {pages}"
