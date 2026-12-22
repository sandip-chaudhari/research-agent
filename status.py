"""The Status of an answer: done, partial or failed, decided from its Steps by code, never by the model.

Done:    every Citation, quote and number in the answer appears word for word in a Step's result,
         and no Step errored or came back empty.
Partial: at least one Citation checks out, but something else does not, or a Step errored or came back empty.
Failed:  no Step, no Citation that checks out, or the answer says it could not find the answer.

A Citation is a Document's file name (with its page, when given) or a URL: a Moment's youtu.be link with
its second, or a Web page. Table Citations (Part B) are not checked yet.
"""

import re

URL = re.compile(r"https?://[^\s)\]>\"'`]+")
FILE_PAGE = re.compile(r"([\w.\-]+\.pdf)(?:,?\s*(?:pages?|pp?\.)\s*(\d+)(?:\s*[-–]\s*(\d+))?)?", re.IGNORECASE)
QUOTE = re.compile(r"[\"“]([^\"”]{12,})[\"”]")
CLOCK = re.compile(r"\b\d{1,2}:\d{2}(?::\d{2})?\b")
LIST_MARKER = re.compile(r"^\s*(?:\d+[.)]|\[\d+\])\s", re.MULTILINE)
NUMBER = re.compile(r"(?<![\w.\-/])\d+(?:[.,]\d+)*(?![\w])")
NOT_FOUND = re.compile(r"\b(?:could ?n[o']t|can ?n?[o']t|cannot|unable to|did ?n[o']t|was not able to) find\b"
                       r"|\bno (?:relevant )?(?:information|results|passages|mention)s? (?:was |were )?found\b",
                       re.IGNORECASE)
ERRORED = re.compile(r"Search error:|Traceback|['\"]error['\"]:")
EMPTY = re.compile(r"No (?:passages|video moments|results) found\.")


def squash(text: str) -> str:
    return " ".join(text.split())


def cited_pages(results: str) -> list[tuple[str, int, int]]:
    """The (file, first page, last page) of every Passage the Steps returned."""
    return [(file, int(start), int(end or start))
            for file, start, end in re.findall(r"([\w.\-]+\.pdf), pages? (\d+)(?:-(\d+))?", results)]


def check_status(answer: str, steps: list[dict]) -> tuple[str, str]:
    """Decide done, partial or failed from what the agent actually did. Return (status, reason)."""
    if not steps:
        return "failed", "no tool was called"
    if NOT_FOUND.search(answer):
        return "failed", "the answer says it could not find the answer"

    results = "\n".join(str(step["result"]) for step in steps)
    flat = squash(results)
    passages = cited_pages(results)

    citations: dict[str, bool] = {}
    for url in URL.findall(answer):
        url = url.rstrip(".,;:!?")
        citations[url] = url in results
    for file, start, end in FILE_PAGE.findall(answer):
        if not start:
            citations[file] = file in results
            continue
        first, last = int(start), int(end or start)
        citations[f"{file}, page {start}" + (f"-{end}" if end else "")] = any(
            f == file and s <= last and first <= e for f, s, e in passages)

    others: dict[str, bool] = {}
    for quote in QUOTE.findall(answer):
        others[f'"{quote}"'] = squash(quote) in flat
    prose = QUOTE.sub(" ", URL.sub(" ", FILE_PAGE.sub(" ", answer)))
    prose = LIST_MARKER.sub(" ", CLOCK.sub(" ", prose))
    for number in NUMBER.findall(prose):
        others[number] = re.search(rf"(?<![\w.]){re.escape(number)}(?![\w])", results) is not None

    checked = [name for name, ok in citations.items() if ok]
    if not checked:
        return "failed", ("no Citation in the answer checks out: " + ", ".join(citations)) if citations \
            else "the answer cites no Source"

    problems = [f"not in any result: {name}" for name, ok in {**citations, **others}.items() if not ok]
    problems += [f"{step['tool']} errored" for step in steps if ERRORED.search(str(step["result"]))]
    problems += [f"{step['tool']} came back empty" for step in steps if EMPTY.search(str(step["result"]))]
    if problems:
        return "partial", "; ".join(problems)
    return "done", f"all {len(citations)} Citations and {len(others)} quotes and numbers appear in the Steps"
