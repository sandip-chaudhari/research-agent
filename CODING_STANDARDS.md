# Coding standards

Read at review time. Lint, tests and the `data/` rule are enforced by `.githooks/pre-commit` and CI, so they
are not repeated here; these are the judgement calls no check can make.

## Tests feed the seam its production input

A test passes a function the exact value its real caller builds: the same type, the same serialisation,
the same escaping. When the caller is `agent.py`, build the input the way `agent.py` builds it. A simplified
stand-in (a plain string where production sends `str(dict)`) hides exactly the bugs that live in the gap.

_Why:_ `check_status` passed every test on plain strings while failing on real tool results, where
`str(dict)` turned newlines into `\n` and apostrophes into `\'`.

## One source for text that another module parses

When one module reads another module's output text (a "nothing found" message, a `file.pdf, page N` header,
a Moment link), both import that wording from one shared place (`common/formats.py`). A literal that is
written in one module and matched in another is a review finding.

_Why:_ `status.py` once hard-coded the searches' wording; a change of wording there would have broken
the Status silently.

## Glossary terms in names, docstrings and messages

Domain concepts use the `GLOSSARY.md` term, not a synonym from its _Avoid_ list (Moment, not timestamp;
Document, not paper). A format's own vocabulary is fine where the code is about that format ("cue" inside
the `.srt` parser; "chunk" inside the indexing code).
