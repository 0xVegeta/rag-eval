"""Turns a question into an answer."""
from dataclasses import asdict

from rag.llm import ask_model
from rag.load import load_documents
from rag.trace import step

INSTRUCTIONS = (
    "You are the help desk of Kestrel Supply, an outdoor gear shop. "
    "Answer the employee's question in one or two short sentences. "
    "Give a specific answer, not general advice."
)


def answer(question, fresh=False):
    with step("load") as s:
        documents = load_documents()
        s.out = {"documents": [{"name": d.name, "title": d.title, "words": len(d.text.split())} for d in documents]}

    # HINT 1: Pick the document here, before the prompt is built.
    # HINT 2: Then change the build_prompt() call below: its second input is now a list with only
    # the picked document, [picked].
    # HINT 3: To see your new step on the course page, wrap it the way the load step above does
    # it:
    #     with step("pick", question=question) as s:
    #         picked = pick_by_title(question, documents)
    #         s.out = {"documents": [{"name": picked.name, "title": picked.title, "words": len(picked.text.split())}]}

    with step("prompt", question=question) as s:
        prompt = build_prompt(question, documents)
        s.out = {"instructions": INSTRUCTIONS, "prompt": prompt, "words": len(prompt.split())}

    with step("model", prompt=prompt) as s:
        reply = ask_model(INSTRUCTIONS, prompt, fresh)
        s.out = asdict(reply)

    return reply.text


def build_prompt(question, documents):
    pasted = "\n\n".join(f"Document: {d.title}\n{d.text}" for d in documents)
    return f"{pasted}\n\nQuestion: {question}"


# HINT 1: Build a function here, pick_by_title(question, documents), that returns the one document
# whose title shares the most words with the question.
# HINT 2: Turn the question into a set of lower-case words, and do the same with each title. Count
# what the two sets share. The document with the highest count wins.
# HINT 3: In Python, set(re.findall(r"[a-z0-9-]+", text.lower())) makes such a set. It needs
# `import re` at the top of the file.
# a & b is what two sets share, and len(...) counts it.
# max(documents, key=lambda d: ...) returns the document with the highest number.

def pick_by_title(question, documents):
    
