# rag-eval

A help desk bot that answers employees' questions from a company handbook, and an evaluation suite that measures how good those answers are.

It is retrieval-augmented generation (RAG) in plain Python, without a RAG framework. Every answer names its source, and the bot says so when the handbook has no answer.

```
$ python -m rag ask "My laptop was stolen, what do I do?"
Call the security hotline on extension 7700 within 1 hour, at any hour, so the team
can lock and wipe the laptop remotely.

Source: security.md
```

The handbook belongs to Kestrel Supply, an invented outdoor gear shop. Because the company doesn't exist, a model can't know the answers without reading the documents.

## Features

- **Hybrid search:** combines keyword search with search by meaning, then reranks the results
- **Citations:** every answer names the document it comes from
- **Follow-up questions:** "What about contractors?" is understood from the conversation so far
- **Access control:** people only get answers from documents they may read, and outdated versions are left out
- **Evaluation:** scores the search and the answers separately, on 40 test questions
- **Quality gate:** a change that lowers the scores fails the check

## How it works

```mermaid
flowchart LR
    subgraph Ingest
        D[Documents] --> C[Chunk] --> E[Embed] --> I[(Index)]
    end
    subgraph Answer
        Q[Question] --> R[Rewrite] --> K[Keyword search] & V[Vector search]
        K & V --> M[Merge] --> RR[Rerank] --> AC[Access check] --> P[Prompt] --> L[Model] --> A[Answer with source]
    end
    I --> K & V
```

**Ingest** runs ahead of time. It splits the documents into chunks, turns them into embeddings and stores both in a local index. Only new and changed documents are processed again.

**Answer** runs for every question:

1. A follow-up question is rewritten so that it makes sense on its own.
2. Keyword search finds exact terms such as error codes. Vector search finds text with the same meaning.
3. Both result lists are merged, and a reranker picks the best chunks.
4. Chunks the person may not see are removed.
5. The model answers from the remaining chunks and names its source.

Embedding, search and reranking run on your own computer. Only the prompts for the language model leave it.

## Setup

You need Python 3.13 and one of these for the language model:

- [Claude Code](https://claude.com/claude-code), signed in (the default)
- an OpenAI API key

```sh
git clone https://github.com/0xVegeta/rag-eval.git
cd rag-eval
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m rag ingest
```

The first run downloads the search models to `.cache/models`.

## Usage

| Command | What it does |
|---|---|
| `python -m rag ingest` | Update the index after documents have changed |
| `python -m rag ask "How many vacation days do I get?"` | Answer one question |
| `python -m rag chat` | Ask follow-up questions |
| `python -m rag eval` | Score the search and the answers |
| `python -m rag serve` | Start the HTTP API |

Replies are saved in `.cache/llm`, so asking the same question again is free. Add `--fresh` to `ask` to get a new one.

Set `RAG_TRACE=1` to see what each step received and produced.

## Evaluation

A wrong answer has two possible causes: the search didn't find the right text, or the model misused it. They need different fixes, so they are scored separately.

| Part | Question | How it is scored |
|---|---|---|
| Search | Was the right text found? | Recall@k and mean reciprocal rank |
| Answers | Is the answer correct and backed by its source? | A language model compares it with the reference answer |

The 40 test questions cover the cases that usually go wrong:

| Kind | Example of what it tests |
|---|---|
| Direct | The question uses the handbook's own words |
| Reworded | The question uses different words for the same thing |
| Codes | Exact terms, such as an error code |
| Multiple sources | The answer needs more than one passage |
| Exceptions | A rule applies, except in one case |
| Outdated | An older version of a document says something else |
| Permission | The answer is in a document the person may not read |
| Not in the handbook | The right answer is "I don't know" |

The same evaluation runs on every pull request.

## Configuration

Copy `.env.example` to `.env` to change a setting.

| Variable | Default | Meaning |
|---|---|---|
| `ANSWER_WITH` | `claude-code` | Who writes the answers: `claude-code` or `openai` |
| `OPENAI_API_KEY` | none | Only needed with `openai` |

## Use your own documents

Replace the Markdown files in `docs/` and run `python -m rag ingest`. Each file starts with a header:

```
---
title: Annual Leave Policy
status: current
effective: 2026-01-01
access: all
---
```

`status` marks outdated versions, and `access` says who may read the document. The bot's instructions are in `rag/answer.py`.
