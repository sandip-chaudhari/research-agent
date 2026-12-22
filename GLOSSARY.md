# Research Agent

An assistant that answers a robotics engineer's questions about sim-to-real policy transfer (Isaac Sim / Isaac Lab), using only what its sources say, and cites every fact.

## People

**Engineer**:
The one user the assistant serves: a robotics engineer training policies in simulation and transferring them to a real arm (SO-ARM101).
_Avoid_: Student, customer, client

## Sources

**Source**:
One of the four places the assistant may take facts from: Documents, Videos, the Web, or Tables.
_Avoid_: Knowledge base, corpus, data

**Document**:
A research paper (PDF) the Engineer collected.
_Avoid_: Doc, file, paper

**Passage**:
A piece of a Document returned by a search, always identified by its file name and page number.
_Avoid_: Chunk, snippet, section

**Video**:
A tutorial video the Engineer collected, with its transcript.
_Avoid_: Clip, recording

**Moment**:
A window of roughly thirty seconds of a Video's transcript, identified by the Video's title, its start time and a link that opens the Video at that second.
_Avoid_: Clip, segment, cue, timestamp

**Web page**:
A public page found by a web search, identified by its URL.
_Avoid_: Search result, link

**Table**:
A table of rows the assistant can query. The current Tables (companies, meetings) are sample sales data kept for the Part B grading, and are unrelated to the Engineer's robotics work.
_Avoid_: Database, sheet

## Answers

**Citation**:
The identifier of a Source next to a fact in an answer: a file name and page, a Moment's link, a URL, or a Table and the query that was run on it.
_Avoid_: Reference, source (as a verb), link

**Step**:
One tool call the assistant made while answering, together with what the tool returned.
_Avoid_: Action, turn, hop

**Status**:
The verdict code gives on an answer, judged from its Steps and not by the model: Done, Partial or Failed.
_Avoid_: Score, grade, confidence

**Done**:
Every Citation and number in the answer appears in a Step's result, and no Step errored.

**Partial**:
At least one Citation checks out, but another does not, or a Step errored or came back empty.

**Failed**:
No Citation in the answer checks out, or the assistant says it could not find the answer.
_Avoid_: Error, unanswered
