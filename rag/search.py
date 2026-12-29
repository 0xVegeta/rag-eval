"""Finds the documents that fit a question, by comparing what they mean."""
from dataclasses import dataclass

from rag.load import Document

TOP = 3  # how many documents go into the prompt


@dataclass
class Hit:
    document: Document
    score: float  # how similar it is to the question
