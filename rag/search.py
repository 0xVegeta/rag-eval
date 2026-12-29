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


# HINT 1: Keep a small table above this function: what people say, and what the handbook says
# instead.
# HINT 2: Use it right after the question was split into words: when one of them is in the table,
# add the handbook's words to the set, before anything is scored.
# HINT 3: In Python, {"vacation": "annual leave"} is an object literal, and table.items() is
# Object.entries(table).
# asked |= words("annual leave") adds words to a set.
def search(question, documents):
    asked = words(question)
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
