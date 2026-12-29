"""Turns a question into an answer."""
from dataclasses import asdict

from rag.embed import embed, embed_documents
from rag.llm import ask_model
from rag.load import load_documents
from rag.search import TOP, search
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

    with step("embed", question=question) as s:
        embedded = embed_documents(documents)
        asked = embed([question])[0]
        s.out = {"size": len(asked), "question": [round(float(x), 3) for x in asked[:8]], "documents": [
            {"title": d.title, "words": len(d.text.split()), "embeddings": sum(e.name == d.name for e, _ in embedded)} for d in documents]}

    with step("search") as s:
        ranked = search(asked, embedded)
        hits = ranked[:TOP]
        s.out = {"top": TOP, "ranked": [{"title": h.document.title, "score": float(h.score)} for h in ranked]}

    with step("prompt", question=question) as s:
        prompt = build_prompt(question, [h.document for h in hits])
        s.out = {"instructions": INSTRUCTIONS, "prompt": prompt, "words": len(prompt.split())}

    with step("model", prompt=prompt) as s:
        reply = ask_model(INSTRUCTIONS, prompt, fresh)
        s.out = asdict(reply)

    return reply.text


def build_prompt(question, documents):
    pasted = "\n\n".join(f"Document: {d.title}\n{d.text}" for d in documents)
    return f"{pasted}\n\nQuestion: {question}"
