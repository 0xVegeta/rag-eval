"""Records what each step received and what it produced.

The studio sets RAG_TRACE=1 and reads these lines to draw the checkpoints.
"""
# "The studio" is the course page. This file is the only link between it and your project.
# It has nothing to do with RAG: delete every step() and emit() and you still get the same answer.
#
# When the page runs your project, this file prints lines like these, and the page draws them:
#   @@{"type": "start", "step": "prompt", "in": {"question": "What is a tent?"}}
#   @@{"type": "end", "step": "prompt", "out": {"prompt": "What is a tent?"}, "ms": 0}


# ---------- 1. Bring in tools (all of them come with Python) ----------

# json turns values into JSON text and back.
#   json.dumps({"a": 1})   ->   '{"a": 1}'     (JSON.stringify in JavaScript)
#   json.loads('{"a": 1}') ->   {"a": 1}       (JSON.parse)
import json

# os gives access to the computer around your program. Here: environment variables.
#   os.environ is process.env in Node.
import os

# time has clocks. Here it is used as a stopwatch.
import time

# contextmanager lets you write your own function for use with the word "with". See step() below.
from contextlib import contextmanager

# SimpleNamespace makes an empty object you can put values on.
#   s = SimpleNamespace(out=None)      ->   const s = { out: null }
#   s.out = 5                          ->   s.out = 5
from types import SimpleNamespace


# ---------- 2. Is the course page listening? ----------

# Environment variables are settings handed to a program when it starts. They are always text.
# .get() returns None (Python's null) when the variable doesn't exist, instead of failing.
#   Started by the course page:  RAG_TRACE is "1"     ->   ON = True
#   Started by you:              RAG_TRACE is missing ->   ON = False
ON = os.environ.get("RAG_TRACE") == "1"


# ---------- 3. Send one message to the page ----------

# event is a dict, for example {"type": "error", "message": "No key found"}.
def emit(event):
    # If you started the project yourself, this is False and nothing is printed.
    if ON:
        # Prints:   @@{"type": "error", "message": "No key found"}
        #   "@@"                 marks the line, so the page can tell it apart from the answer
        #   ensure_ascii=False   keeps letters like é as they are, instead of writing \u00e9
        #   flush=True           sends the line right away, so the page can show each step live
        print("@@" + json.dumps(event, ensure_ascii=False), flush=True)


# ---------- 4. Report one step: before, and after ----------

# The @ line is a decorator: it wraps the function below it and gives it an extra ability.
# This one makes step() usable as:   with step("prompt") as s:
@contextmanager
# name is the step's name. **received collects all other named values into one dict:
#   step("prompt", question="What is a tent?")
#   ->   name = "prompt"   and   received = {"question": "What is a tent?"}
def step(name, **received):
    """Usage: with step("search", question=q) as s: s.out = {...}"""
    # The object for notes. It starts empty, and the step fills in s.out.
    s = SimpleNamespace(out=None)

    # Start the stopwatch. perf_counter() returns seconds, for example 100.25.
    # The number means nothing by itself. Only the difference between two of them does.
    started = time.perf_counter()

    # Tell the page: this step begins, and this is what went in.
    emit({"type": "start", "step": name, "in": received})

    # yield pauses this function here and hands s to the "with" line.
    # Now the indented lines under "with" run. When they are done, this function goes on below.
    # If they fail with an error, the lines below are skipped, so the page never gets an "end".
    yield s

    # Stop the stopwatch: how many milliseconds did the step take?
    #   perf_counter() is now 102.75    ->   102.75 - 100.25 = 2.5 seconds
    #   2.5 * 1000 = 2500.0             ->   round() makes it a whole number: 2500
    ms = round((time.perf_counter() - started) * 1000)

    # Tell the page: this step is done, this came out, and it took this long.
    emit({"type": "end", "step": name, "out": s.out, "ms": ms})
