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

    with step("prompt", question=question) as s:
        prompt = build_prompt(question, documents)
        s.out = {"instructions": INSTRUCTIONS, "prompt": prompt, "words": len(prompt.split())}

    with step("model", prompt=prompt) as s:
        reply = ask_model(INSTRUCTIONS, prompt, fresh)
        s.out = asdict(reply)

    return reply.text


# HINT 1: Build one common function here, build_prompt(question, documents), that bundles all the
# documents and the question into one prompt.
# HINT 2: For each document: its title, then its text. An empty line between documents. The
# question comes last, so the model reads it right before it answers.
# HINT 3: In Python, f"Document: {d.title}\n{d.text}" is a template string, like backticks with
# ${} in JavaScript.
# "\n\n".join(texts) is texts.join("\n\n").
def build_prompt(question, documents):
    pasted = "\n\n".join(f"Document: {d.title}\n{d.text}" for d in documents)
    return f"{pasted}\n\nQuestion: {question}"
