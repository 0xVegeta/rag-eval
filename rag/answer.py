"""Turns a question into an answer."""
# This file is the heart of the project. rag/__main__.py calls answer() with your question,
# answer() runs the steps in order, and the text it returns is what you see in the terminal.


# ---------- 1. Bring in tools ----------

# sys is used here for sys.stderr, the terminal's second output, made for logs and errors.
import sys

# asdict comes with Python. This file uses it on one object: the Reply that ask_model() returns.
# A Reply has fixed fields, read with a dot. asdict copies them into a dict, a plain set of
# names and values like { text: "..." } in JavaScript. A dict can be turned into JSON, a Reply can't.
#   reply = Reply(text="A tent for...", tokens_in=714, ...)     reply.text   ->   "A tent for..."
#   asdict(reply)   ->   {"text": "A tent for...", "tokens_in": 714, ...}
from dataclasses import asdict
from pathlib import Path

# ask_model() sends text to the language model and returns its reply. It lives in rag/llm.py.
from rag.llm import ask_model

# step() reports to the course page what goes into a step and what comes out.
# It has no effect on the answer. Without the course page, it prints nothing.
from rag.trace import step


# ---------- 2. The fixed instructions ----------

# These go to the model with every question. They say who it is and how it should answer.
# Often called the "system prompt".
#   - Capital letters are a habit that means "this value never changes", like const in JavaScript.
#   - Python joins texts that stand next to each other, so these three lines are one long text.
#     The round brackets only allow it to be spread over several lines.
#   - The space before each closing quote keeps the sentences apart once they are joined.
INSTRUCTIONS = (
    "You are the help desk of Kestrel Supply, an outdoor gear shop. "
    "Answer the employee's question in one or two short sentences. "
    "Give a specific answer, not general advice."
)

DOCUMENT=Path(__file__).parent.parent.parent/"material"/"docs"/"annual-leave.md"


# ---------- 3. The pipeline ----------

# def makes a function, like "function answer(question, fresh = false) { ... }" in JavaScript.
# Python has no { }. The indented lines below belong to the function.
#   question      your text, for example "What is a three-season tent?"
#   fresh=False   optional. True means: don't use a saved reply, ask the model again.
def answer(question, fresh=False):

    # STEP 1: write the prompt, which is the text the model will read.
    #
    # "with ... as s" runs something before and after the indented lines. Here step() reports
    # "prompt started" before them and "prompt ended" after them. s is a small object for notes.
    #   "prompt"            the name of this step
    #   question=question   left: the label on the course page. Right: the variable with your text.
    with step("prompt", question=question) as s:
        # Put the text for the model into the variable prompt.
        #   prompt = "What is a three-season tent?"
        prompt = f"Document:\n{DOCUMENT.read_text()}\n\nQuestion:{question}"

        # Note what this step made, so the course page can show it. The answer doesn't need this line.
        s.out = {"instructions": INSTRUCTIONS, "prompt": prompt}

    # STEP 2: ask the model. prompt still exists here, because "with" doesn't hide its variables
    # the way { } hides a let in JavaScript.
    with step("model", prompt=prompt) as s:
        # Send both texts to the model and wait. This is the only line here that uses AI.
        # What comes back is a Reply object with several values:
        #   reply.text         "A three-season tent is designed for use in spring, summer, and fall..."
        #   reply.model        "claude-haiku-5-5"
        #   reply.tokens_in    714     how much the model read (a token is a word or a piece of one)
        #   reply.tokens_out   93      how much it wrote
        #   reply.saved        True    the reply came from .cache, so this call was free

        # breakpoint()

        reply = ask_model(INSTRUCTIONS, prompt, fresh)

        # A log for debugging, like console.error() in JavaScript. It prints:
        #   [log] model=claude-haiku-5-5 saved=True
        # file=sys.stderr keeps it out of the answer. A plain print() would show up inside it on the course page.
        print(f"[log] model={reply.model} saved={reply.saved} {type(reply)} ", file=sys.stderr)

        # Note the whole reply for the course page. It has to be a dict there, so asdict() converts it.
        s.out = asdict(reply)

    # Hand back only the text. It goes to print() in rag/__main__.py.
    return reply.text
