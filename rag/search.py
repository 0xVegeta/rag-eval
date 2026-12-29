"""Finds the documents that fit a question, by comparing what they mean."""
from dataclasses import dataclass

from rag.load import Document

TOP = 3  # how many documents go into the prompt


@dataclass
class Hit:
    document: Document
    score: float  # how similar it is to the question


def search(asked, embedded):
    best = {}  # name of a document -> the hit of its best paragraph
    for document, embedding in embedded:
        hit = Hit(document, similarity(asked, embedding))
        if document.name not in best or hit.score > best[document.name].score:
            best[document.name] = hit
    return sorted(best.values(), key=lambda hit: hit.score, reverse=True)


def similarity(a, b):
    """How alike two embeddings are. 1 is the highest: the same meaning."""
    return sum(x * y for x, y in zip(a, b))
