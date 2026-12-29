"""Finds the documents that fit a question, by matching words."""
import math
import re
from dataclasses import dataclass

from rag.load import Document

TOP = 3  # how many documents go into the prompt

# What people say -> what the handbook says.
SAME_MEANING = {
    "vacation": "annual leave",
    "holiday": "annual leave",
    "pto": "annual leave",
}


@dataclass
class Hit:
    document: Document
    score: float
    matched: list  # words found in both, the rarest first


def search(question, documents):
    asked = words(question)
    for said, written in SAME_MEANING.items():
        if said in asked:
            asked |= words(written)
    contents = [words(f"{d.title} {d.text}") for d in documents]

    # A word found in few documents says more than a word found in all of them.
    rarity = {}
    for word in asked:
        found_in = sum(word in content for content in contents)
        if found_in:
            rarity[word] = math.log(len(documents) / found_in)

    hits = []
    for document, content in zip(documents, contents):
        matched = sorted(asked & content, key=rarity.get, reverse=True)
        hits.append(Hit(document, sum(rarity[w] for w in matched), matched))
    hits.sort(key=lambda hit: hit.score, reverse=True)

    unknown = sorted(asked - set(rarity))
    return [hit for hit in hits[:TOP] if hit.score > 0], unknown


def words(text):
    return set(re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower()))
