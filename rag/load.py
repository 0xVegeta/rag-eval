"""Reads the handbook from disk."""
from dataclasses import dataclass
from pathlib import Path

DOCS = Path(__file__).parent.parent / "docs"


@dataclass
class Document:
    name: str   # file name, e.g. "refunds.md"
    title: str
    text: str


def load_documents():
    return [read(path) for path in sorted(DOCS.glob("*.md"))]


def read(path):
    # Each file starts with a small header between two "---" lines.
    _, header, text = path.read_text().split("---\n", 2)
    fields = dict(line.split(": ", 1) for line in header.strip().splitlines())
    return Document(path.name, fields["title"], text.strip())
