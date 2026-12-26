"""The only file that talks to a language model.

Replies are saved in .cache/llm, so asking the same thing twice is free.
"""
import hashlib
import json
import os
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent
CACHE = ROOT / ".cache" / "llm"
load_dotenv(ROOT / ".env")

PROVIDER = os.environ.get("ANSWER_WITH") or "claude-code"
MODELS = {"claude-code": "claude-haiku-5-5", "openai": "gpt-6-luna"}


class ModelError(Exception):
    """The model could not be reached or gave no usable reply."""


@dataclass
class Reply:
    text: str
    model: str
    tokens_in: int
    tokens_out: int
    saved: bool = False  # True when the reply came from .cache


def ask_model(instructions, prompt, fresh=False):
    if PROVIDER not in MODELS:
        raise ModelError(f"ANSWER_WITH is '{PROVIDER}'. Use one of: {', '.join(MODELS)}.")
    model = MODELS[PROVIDER]
    key = hashlib.sha256(json.dumps([model, instructions, prompt]).encode()).hexdigest()
    path = CACHE / f"{key}.json"
    if path.exists() and not fresh:
        return Reply(**{**json.loads(path.read_text()), "saved": True})

    call = _ask_openai if PROVIDER == "openai" else _ask_claude_code
    reply = call(model, instructions, prompt)
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(reply)))
    return reply


def _ask_openai(model, instructions, prompt):
    if not os.environ.get("OPENAI_API_KEY"):
        raise ModelError("No OPENAI_API_KEY found. Add it to project/.env and run again.")
    import openai

    try:
        r = openai.OpenAI().responses.create(
            model=model,
            instructions=instructions,
            input=prompt,
            reasoning={"effort": "low"},
            max_output_tokens=4000,
        )
    except openai.AuthenticationError:
        raise ModelError("OpenAI rejected the key in project/.env.")
    except openai.RateLimitError as e:
        raise ModelError(f"OpenAI refused the call: rate limit or no credit left. {e}")
    except openai.APIError as e:
        raise ModelError(f"OpenAI call failed: {e}")
    if r.status != "completed" or not r.output_text:
        raise ModelError(f"OpenAI gave no full answer (status: {r.status}).")
    return Reply(r.output_text, model, r.usage.input_tokens, r.usage.output_tokens)


def _ask_claude_code(model, instructions, prompt):
    command = ["claude", "-p", "--model", model, "--output-format", "json",
               "--system-prompt", instructions, "--tools", "", "--setting-sources", "",
               "--strict-mcp-config", "--no-session-persistence"]
    # Runs in an empty folder so no project files or settings reach the model.
    with tempfile.TemporaryDirectory() as empty:
        done = subprocess.run(command, input=prompt, capture_output=True, text=True,
                              cwd=empty, timeout=120)
    try:
        r = json.loads(done.stdout)
    except json.JSONDecodeError:
        raise ModelError(f"Claude Code gave no reply: {(done.stderr or done.stdout)[:300]}")
    if r.get("is_error"):
        raise ModelError(f"Claude Code failed: {r.get('result')}")
    u = r["usage"]
    tokens_in = sum(u.get(k) or 0 for k in
                    ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    return Reply(r["result"], model, tokens_in, u["output_tokens"])
