# Research Agent

A local RAG research assistant: it answers questions from the papers and video transcripts you put in
`data/`, citing every fact: a paper's file and page, or a video's exact words with a link that opens the
video at that second. It can also search the web. Every answer ends in a Status (`done`, `partial` or
`failed`) that the code decides, not the model.

It was built and tested on robotics sim-to-real research (Isaac Sim / Isaac Lab papers and tutorials, an
SO-ARM101 arm), but nothing in the search or Status code is tied to robotics: it works for any research
topic whose PDFs and YouTube transcripts you add to `data/`. See [Use it for your own research](#use-it-for-your-own-research).

## Use it for your own research

1. **Add your files to `data/`.** A fresh clone has the `data/` folders but they are empty. Put your PDFs
   in `data/docs/` and your YouTube transcripts in `data/videos/` (see [Your data](#your-data-data) for the
   file names). If you already have files there, remove the ones you no longer want searched.
2. **Rebuild the index:** `python index.py`.
3. **Adapt the instruction, using the shipped one as a reference example.** `INSTRUCTION` in `agent.py`
   tells the model who it is answering and about what. As shipped, it is written for robotics sim-to-real
   research (a robotics engineer training policies in Isaac Sim / Isaac Lab for an SO-ARM101 arm); keep it
   as a worked example of a good instruction. For another topic, change its first two lines to your own
   reader and subject, and keep the rest: the citation rules (file and page, one quoted Line with its link,
   URLs) are what the Status line checks.
4. **Optionally, update [GLOSSARY.md](GLOSSARY.md):** its **Engineer** entry describes the robotics user;
   the other terms (Document, Passage, Video, Line, Moment, Citation, Status) apply to any topic.
5. **Ask away:** `python agent.py "<your question or search string>"`.

Terms such as Passage, Line, Moment and Status are defined in [GLOSSARY.md](GLOSSARY.md).

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # then set OPENAI_API_KEY, and TAVILY_API_KEY or SERP_API_KEY for web search
git config core.hooksPath .githooks    # before each commit: refuse files in data/, run ruff and the tests
```

On an Intel Mac, `chromadb` will not install as is: it requires `onnxruntime`, which has no Intel-Mac build.
This project does not use it (embeddings come from OpenAI), so install Chroma without it:

```bash
pip install --no-deps chromadb
pip install build pydantic pydantic-settings pybase64 "uvicorn[standard]" numpy typing-extensions \
  opentelemetry-api opentelemetry-exporter-otlp-proto-grpc opentelemetry-sdk tokenizers pypika tqdm \
  overrides importlib-resources grpcio bcrypt typer kubernetes tenacity pyyaml mmh3 orjson httpx rich jsonschema
```

## Your data (`data/`)

A fresh clone comes with these folders **empty**: git keeps only a `.gitkeep` placeholder in each, and
`.gitignore` ignores everything else in them. So whatever you add stays on your machine and is never
committed or pushed: your papers, transcripts, tables and the index built from them. Add your own files
before running `python index.py`.

| Folder         | What goes in it                                                        | Searched by     |
|----------------|------------------------------------------------------------------------|-----------------|
| `data/docs/`   | Research papers as PDFs                                                | `search_docs`   |
| `data/videos/` | YouTube transcripts as `<title> [<YouTube id>].en-orig.srt`            | `search_videos` |
| `data/tables/` | CSV tables for the SQL tools (Part B)                                  | SQL tools       |
| `data/vectordb/` | The search index, built by `python index.py` (do not edit)           | both searches   |

Video transcripts must keep yt-dlp's file name, `<title> [<11-character YouTube id>].en-orig.srt`: the title
and the id (used for the `https://youtu.be/<id>?t=<seconds>` links) are read from it. For example:

```bash
yt-dlp --skip-download --write-auto-subs --sub-langs en-orig --convert-subs srt -o "data/videos/%(title)s [%(id)s]" <url>
```

## How text and videos are chunked and embedded

Both kinds of Source go through one shared chunking function, `common/chunking.py`, built on
[Chonkie](https://docs.chonkie.ai):

```python
Pipeline().chunk_with("semantic", threshold=0.3, chunk_size=1024)
```

- **Semantic chunking.** Chonkie splits the text into sentences, embeds them with a small local model
  (`minishlab/potion-base-32M`), and keeps adding neighbouring sentences to a chunk while they stay similar
  (similarity threshold `0.3`). It starts a new chunk when the topic shifts or the chunk would pass `1024`
  tokens (counted by that model's tokenizer). The local model only decides where chunks end; it costs nothing
  and calls no API.
- **Documents (PDFs).** Each PDF is read with PyMuPDF and chunked as one whole text, sentences ending at
  `. `, `! `, `? ` or a newline. Each chunk remembers the page(s) it spans and the nearest section heading
  before it (a short line set larger than the body text, or numbered like `3 Method` / `II. RELATED WORK`).
  Headings are a best guess; the page is what gets cited.
- **Videos (transcripts).** YouTube's rolling auto-captions repeat every line; they are read into Lines, each
  caption line once, word for word (caption mistakes included), with the second it starts. The Lines are
  chunked with the newline as the only sentence end, so a Line is never split across chunks, and every Line
  keeps its own start time.
- **Embedding and storage.** Each chunk is embedded with OpenAI `text-embedding-3-small` and stored in
  [Chroma](https://www.trychroma.com/) on disk in `data/vectordb/`, one collection for Documents and one for
  Videos.

### Regenerate the embeddings

Run this after adding, removing or changing files in `data/docs/` or `data/videos/`, or after changing the
chunking settings. Each run replaces what was indexed before.

```bash
python index.py            # Documents and Videos
python index.py docs       # just the Documents
python index.py videos     # just the Videos
python index.py --stats    # only chunk and print chunk sizes: no embedding, no OpenAI key, index untouched
```

It needs `OPENAI_API_KEY` and takes a minute or two for a dozen papers and a handful of videos. Each run prints
the number of chunks and their size in tokens (mean, median, max).

To tune the chunking (`THRESHOLD` and `CHUNK_SIZE` in `common/chunking.py`), change the value and run
`python index.py --stats` until the sizes look right, then re-index once. `--stats` uses only Chonkie's local
model, so trying a value costs no embedding calls.

## Ask a question (local RAG search)

```bash
python agent.py "<your question or search string>"
```

For example:

```bash
python agent.py "In the Real2Sim tutorial, what does the speaker use to read the SO-ARM101 joint states?"
python agent.py "How does X-SIM transfer image-based policies from simulation to the real robot?"
```

The examples come from the robotics papers and videos this project was built with; ask about whatever is in
your own `data/`. The agent chooses its tools:

- `search_docs`: the 5 best Passages from your PDFs, each headed `file.pdf, page N` (or `pages N-M`) and
  its section;
- `search_videos`: the 3 best transcript chunks, every Line shown as `[mm:ss](https://youtu.be/<id>?t=<s>) <words>`;
- `search_web`: the web, through Tavily or SerpApi.

It prints each tool call and what came back, then the answer and its Status line:

```
The speaker uses a ROS 2 joint state reader ...
Source: "how to control the S Soom 101 with a ROS" https://youtu.be/VChG0cn05_0?t=1

Status: done (all 1 Citations and 2 quotes and numbers appear in the Steps)
```

- **done**: every Citation, quote and number in the answer appears word for word in what a tool returned,
  and no search errored or came back empty.
- **partial**: at least one Citation checks out, but something else does not, or a search errored or came
  back empty. The reason names what did not check out.
- **failed**: no tool was called, no Citation checks out, or the answer says it could not find the answer.

To run a whole set of questions and get a report to mark by hand, copy `questions.example.json` to
`questions.json`, write your questions, and run `python run_questions.py`.

## Traces

If [Phoenix](https://phoenix.arize.com/) is running, every question is sent to it as one trace, with each
model call, tool call and embedding call as its own step and the Status on the root span:

```bash
uvx --from arize-phoenix phoenix serve    # then open http://localhost:6006
```

## Tests

```bash
python -m pytest tests/
ruff check .
```

The tests make their own files and need neither `data/` nor an OpenAI key (the chunking test downloads
Chonkie's small local model on first run). The pre-commit hook in `.githooks/` and the GitHub Actions job in
`.github/workflows/ci.yml` run both, and refuse any committed file in `data/` other than a `.gitkeep`.
Review-time conventions are in [CODING_STANDARDS.md](CODING_STANDARDS.md).

## Layout

```
agent.py            the agent: tools, instruction, one trace per question
index.py            rebuilds the search index
status.py           check_status: done / partial / failed
common/             shared chunking (Chonkie), the Chroma store, and the wording searches and Status share
search_docs/        PDF reading, Document indexing and search
search_videos/      transcript reading, Video indexing and search
tests/              tests for the four seams above
data/               your files (docs/, videos/, tables/) and the index (vectordb/): empty in git
```
