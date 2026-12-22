# Spec: Document search, Video search, Status line, Traces

Status: ready-for-agent

Terms (Passage, Line, Moment, Citation, Step, Status) are defined in `GLOSSARY.md`.

## Problem

The starter agent's `search_docs`, `search_videos` and `check_status` are stubs. The Engineer needs answers
that cite the exact page of a Document or the exact Moment of a Video, and a Status that code, not the model,
decides from what the tools really returned.

## Requirements

### Shared chunking (one reusable module)

1. One chunking function used by both Documents and Videos, in its own module.
2. It chunks with Chonkie: `Pipeline().chunk_with("semantic", threshold=0.3, chunk_size=1024)`.
   - Originally `chunk_with("recursive", chunk_size=512)`, then `("semantic", threshold=0.8, chunk_size=1024)`;
     the threshold was lowered to 0.5 because 0.8 gave ~80-token chunks, then to 0.3 because 0.5 still gave
     ~110-token chunks.
3. Chunk boundaries are found by Chonkie's default local model (`potion-base-32M`), not by OpenAI (Q13).
   That model's tokenizer counts `chunk_size` (Chonkie offers no other tokenizer for the semantic chunker;
   this replaces the earlier choice of tiktoken `cl100k_base`).
4. Callers may set the sentence delimiter. Transcripts use `"\n"` so each Line is one sentence and is never
   split across chunks (Q14). Documents use Chonkie's default (`. `, `! `, `? `, newline).
5. Chunks, joined in order, give back the input text exactly.

### Vector store

6. Chroma, persisted in `data/vectordb/` (git-ignored), one collection per Source kind: `documents`, `videos`.
7. Search embeddings: OpenAI `text-embedding-3-small` (Q4).
8. The index is built by an explicit command, `python index.py [docs|videos]`; the agent never indexes on
   startup (Q7). Rebuilding replaces a collection whole.

### Document search (`search_docs`, in its own folder)

9. Read each PDF in `data/docs/` with PyMuPDF (Q5) and chunk the whole Document.
10. Each Passage carries its file name, the page(s) it spans, and the nearest section heading before it
    when one can be found (Q1c). The page is the checkable part of the Citation; the heading is best effort.
11. Return the top 5 Passages (Q8), each headed `file.pdf, page N` (or `pages N-M`) and `section "..."`.
12. With nothing indexed, return `No passages found.`

### Video search (`search_videos`, in its own folder)

13. Read each `data/videos/*.srt` (YouTube rolling auto-captions) into Lines: each caption line once,
    word for word, caption mistakes included, with the second it starts (Q6).
14. The Video title and YouTube id come from the file name `<title> [<id>].en-orig.srt`.
15. Index the Lines with the same chunking policy (requirement 2, delimiter per requirement 4).
16. Return the top 3 chunks (Q8). Each names the Video, its start time and link, then every Line prefixed
    by its own time and a link that opens at that second: `[mm:ss](https://youtu.be/<id>?t=<s>) <Line>` (Q2).
17. With nothing indexed, return `No video moments found.`

### The instruction (Q11)

18. `INSTRUCTION` is written for the Engineer (sim-to-real with Isaac Sim / Isaac Lab onto an SO-ARM101).
19. A Video answer quotes one Line word for word, in double quotes, and gives that Line's link.
20. A Document answer cites `file.pdf, page N`. Numbers are copied exactly. If nothing is found, it says so.

### Status line (`check_status`, TODO 3) (Q9)

21. Every answer ends in done, partial or failed, set by code from the Steps, never by the model.
22. **Done**: every Citation (file + page, URL, Moment link), every quote and every number in the answer
    appears word for word in a Step's result, and no Step errored or came back empty.
23. **Partial**: at least one Citation checks out, but a Citation, quote or number does not, or a Step
    errored or came back empty. A cited page counts only if it lies within the pages a returned Passage spans.
24. **Failed**: no Step was taken, no Citation checks out, the answer cites nothing, or the answer says it
    could not find the answer.
25. The reason names what did not check out.
25a. Status is judged on the text each tool returned, as the model read it (not a wrapper's repr), and a
     Moment link checks out only with exactly its second (`?t=6` does not pass for `?t=64`).
26. Out of scope for now: Table Citations (Part B).

### Traces (Q10)

27. Every question is one Phoenix trace: a root span with the question as input, the answer as output, and
    the Status and reason as attributes; each model call and tool call is its own span beneath it.
28. OpenAI embedding calls appear in the trace (via `openinference-instrumentation-openai`, Q12).
    No extra spans are added inside the tools.

### Layout

29. `search_docs/` and `search_videos/` are separate folders, each with its own indexing and search code,
    called from the higher-level `agent.py` and `index.py`; the shared chunking and store live in `common/`.

## Tested seams (agreed)

- Reading a `.srt` into Lines (real caption excerpt).
- The shared chunking function (real transcript, real local boundary model).
- `search_docs` / `search_videos` over a temporary index with a fake embedding (output format, not retrieval quality).
- `check_status` (one test per rule).

Not unit-tested, checked by hand: PDF reading on the real papers, Phoenix traces, the instruction.
