"""Records what each step received and what it produced.

The studio sets RAG_TRACE=1 and reads these lines to draw the checkpoints.
"""
import json
import os
import time
from contextlib import contextmanager
from types import SimpleNamespace

ON = os.environ.get("RAG_TRACE") == "1"


def emit(event):
    if ON:
        print("@@" + json.dumps(event, ensure_ascii=False), flush=True)


@contextmanager
def step(name, **received):
    """Usage: with step("search", question=q) as s: s.out = {...}"""
    s = SimpleNamespace(out=None)
    started = time.perf_counter()
    emit({"type": "start", "step": name, "in": received})
    yield s
    ms = round((time.perf_counter() - started) * 1000)
    emit({"type": "end", "step": name, "out": s.out, "ms": ms})
