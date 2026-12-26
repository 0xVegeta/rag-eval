"""Turns a question into an answer."""
from dataclasses import asdict

from rag.llm import ask_model
from rag.trace import step

INSTRUCTIONS = (
    "You are the help desk of Kestrel Supply, an outdoor gear shop. "
    "Answer the employee's question in one or two short sentences. "
    "Give a specific answer, not general advice."
)


def answer(question, fresh=False):
    with step("prompt", question=question) as s:
        prompt = question
        s.out = {"instructions": INSTRUCTIONS, "prompt": prompt}

    with step("model", prompt=prompt) as s:
        reply = ask_model(INSTRUCTIONS, prompt, fresh)
        s.out = asdict(reply)

    return reply.text
