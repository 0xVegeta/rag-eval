"""Reads the handbook from disk."""
from dataclasses import dataclass
from pathlib import Path

DOCS = Path(__file__).parent.parent / "docs"


@dataclass
class Document:
    name: str   # file name, e.g. "refunds.md"
    title: str
    text: str


# HINT 1: Build one function here, load_documents(), that reads every .md file in docs/ and
# returns a list of Documents.
# HINT 2: read(path) below already does the work for one file. So: get all the paths, call read()
# on each one, return the results as a list.
# HINT 3: In Python, DOCS.glob("*.md") gives all the paths, and sorted(...) puts them in order.
# [f(x) for x in things] is Python's things.map(x => f(x)).
def load_documents:
    file = open("doc/annual-leave.md")

    try:
        file_text = file.read()
    finally:
        file.close()
        



def read(path):
    # Each file starts with a small header between two "---" lines.
    _, header, text = path.read_text().split("---\n", 2)
    fields = dict(line.split(": ", 1) for line in header.strip().splitlines())
    return Document(path.name, fields["title"], text.strip())
