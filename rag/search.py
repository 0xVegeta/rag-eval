"""Finds the documents that fit a question, by matching words."""
import math
import re
from dataclasses import dataclass

from rag.load import Document

TOP = 3  # how many documents go into the prompt


@dataclass
class Hit:
    document: Document
    score: float
    matched: list  # words found in both, the rarest first


# HINT 1: Build the search here, search(question, documents). Score every document by the words it
# shares with the question, and return the best few.
# HINT 2: First find out what each word of the question is worth. Count how many documents have
# it: in all of them, it is worth nothing. In one of them, it is worth a lot. In none, it belongs
# in unknown.
# HINT 3: Then the score of a document is the sum of what its matched words are worth. Make one
# Hit per document, sort them by score, drop those without points, keep the first TOP.
# HINT 4: In Python, math.log(len(documents) / found_in) is a good worth for a word: 0 when every
# document has it, and higher the rarer it is.
# a & b is what two sets share. hits.sort(key=lambda h: h.score, reverse=True) sorts, best first.
# hits[:TOP] is hits.slice(0, TOP).

def search(question, documents):
    question_words = words(question)
    document_words = words()




def words(text):
    return set(re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower()))
