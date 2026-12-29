"""Turns texts into embeddings: lists of numbers that stand for what a text means."""
from functools import cache
from pathlib import Path

from fastembed import TextEmbedding

MODEL = "BAAI/bge-small-en-v1.5"  # small and free, and it runs on this computer
SAVED = Path(__file__).parent.parent / ".cache" / "models"


def embed_documents(documents):
    """A pair for every document: the document and its embedding."""
    embeddings = embed([f"{d.title}\n{d.text}" for d in documents])
    return list(zip(documents, embeddings))


def embed(texts):
    """One embedding for each text. Texts with a similar meaning get similar numbers."""
    return list(open_model().embed(texts))


@cache
def open_model():
    """Opens the model once and keeps it open."""
    return TextEmbedding(MODEL, cache_dir=str(SAVED))
