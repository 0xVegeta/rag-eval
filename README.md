# rag-eval

A help desk bot that answers employees' questions from a company handbook. It finds the documents that fit the question and lets a language model answer from those, not from memory.

It is retrieval-augmented generation (RAG) in plain Python, without a RAG framework, so every step is short enough to read. The next goal is in the name: measuring how good the search and the answers are.

```
$ python -m rag ask "My laptop was stolen, what do I do?"
Call the security hotline on extension 7700 within 1 hour, at any hour, so the team
can lock and wipe the laptop remotely. Also bring any borrowed gear and your badge
to the IT desk on floor 2 if you need a loan laptop the same day.
```

The handbook belongs to Kestrel Supply, an invented outdoor gear shop. Because the company doesn't exist, a model can't know the answers without reading the documents.

## How it works

```mermaid
flowchart LR
    H[Handbook] --> L[Load] --> E[Embed]
    Q[Question] --> E
    E --> S[Search] --> P[Build prompt] --> M[Ask model] --> A[Answer]
```

| Step | File | What it does |
|---|---|---|
| Load | `rag/load.py` | Reads the Markdown files in `docs/` |
| Embed | `rag/embed.py` | Turns texts into vectors with `bge-small-en-v1.5`, on your own computer |
| Search | `rag/search.py` | Ranks the documents by similarity to the question and keeps the best 3 |
| Prompt | `rag/answer.py` | Puts those documents and the question into one prompt |
| Model | `rag/llm.py` | Gets the answer from Claude or OpenAI and saves it |

Only the final prompt leaves your computer. Embedding and search run locally.

## Setup

You need Python 3.13 and one of these to write the answers:

- [Claude Code](https://claude.com/claude-code), signed in (the default)
- an OpenAI API key

```sh
git clone https://github.com/0xVegeta/rag-eval.git
cd rag-eval
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The first question downloads the embedding model (about 67 MB) to `.cache/models`.

## Usage

```sh
python -m rag ask "How many vacation days do I get?"
```

Replies are saved in `.cache/llm`, so asking the same question again is free. Add `--fresh` to get a new one.

To see what each step received and produced:

```sh
RAG_TRACE=1 python -m rag ask "How many vacation days do I get?"
```

## Configuration

Copy `.env.example` to `.env` to change a setting.

| Variable | Default | Meaning |
|---|---|---|
| `ANSWER_WITH` | `claude-code` | Who writes the answers: `claude-code` or `openai` |
| `OPENAI_API_KEY` | none | Only needed with `ANSWER_WITH=openai` |

To use your own documents, replace the files in `docs/`. Each one starts with a small header that holds its title:

```
---
title: Annual Leave Policy
---
```

The bot's instructions are in `rag/answer.py`.

## Known limits

- The handbook is embedded again for every question. That is fine for 14 documents, but not for thousands.
- The model gets whole documents, even when one paragraph would do.
- Answers don't name their source yet.

## Roadmap

- [x] Answer from the handbook
- [x] Search by meaning
- [ ] Send only the passages that matter
- [ ] Store the embeddings in an index
- [ ] Cite the source of every answer
- [ ] Score the search against a set of test questions
- [ ] Score the answers, and check them on every change
- [ ] Combine keyword search with search by meaning, and rerank the results
- [ ] Answer follow-up questions
- [ ] Show people only the documents they may read
