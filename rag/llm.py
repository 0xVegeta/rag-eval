"""The only file that talks to a language model.

Replies are saved in .cache/llm, so asking the same thing twice is free.
"""
# Everything goes through ask_model(), in section 5:
#   1. Was this exact question asked before? Then return the saved reply.
#   2. If not, ask the model, through Claude Code or OpenAI.
#   3. Save the reply for next time, and return it.


# ---------- 1. Bring in tools ----------

# These come with Python.
# hashlib makes a fingerprint of a text. The same text always gives the same fingerprint.
import hashlib
# json turns values into JSON text and back, like JSON.stringify and JSON.parse.
import json
# os is used here for environment variables. os.environ is process.env in Node.
import os
# subprocess starts other programs, like child_process in Node. Here it starts the claude command.
import subprocess
# tempfile makes temporary folders that delete themselves.
import tempfile
# dataclass makes small classes that only hold values. asdict turns such an object into a dict.
from dataclasses import asdict, dataclass
# Path works with files and folders, like path and fs together in Node.
from pathlib import Path

# This one is an extra package. It reads settings from a file called .env, like dotenv in Node.
from dotenv import load_dotenv


# ---------- 2. Folders and settings ----------

# __file__ is the path of this file. Each .parent goes one folder up:
#   .../project/rag/llm.py   ->   .../project/rag   ->   .../project
ROOT = Path(__file__).parent.parent

# With a Path, / joins folder names:   .../project/.cache/llm
CACHE = ROOT / ".cache" / "llm"

# Read project/.env, if there is one, and add its lines to os.environ.
#   ANSWER_WITH=openai   ->   os.environ["ANSWER_WITH"] is "openai"
load_dotenv(ROOT / ".env")

# Who answers? Take ANSWER_WITH, or "claude-code" if it is missing or empty.
# "or" works like || in JavaScript.
PROVIDER = os.environ.get("ANSWER_WITH") or "claude-code"

# Which model belongs to which provider:   MODELS["claude-code"]   ->   "claude-haiku-5-5"
MODELS = {"claude-code": "claude-haiku-5-5", "openai": "gpt-6-luna"}


# ---------- 3. The project's own error ----------

# In JavaScript: class ModelError extends Error {}
# Having its own type lets rag/__main__.py catch exactly this problem and nothing else.
class ModelError(Exception):
    """The model could not be reached or gave no usable reply."""


# ---------- 4. What a reply looks like ----------

# @dataclass writes the constructor for you, so this works right away:
#   r = Reply("A tent for...", "claude-haiku-5-5", 714, 93)
#   r.text        ->   "A tent for..."
#   r.tokens_in   ->   714
# ": str" and ": int" say which type is meant, like in TypeScript. Python itself doesn't check them.
@dataclass
class Reply:
    # The answer itself.
    text: str
    # Which model wrote it.
    model: str
    # How much the model read. A token is a word or a piece of a word. Models are paid per token.
    tokens_in: int
    # How much the model wrote.
    tokens_out: int
    # "= False" makes it optional, so the example above could leave it out.
    saved: bool = False  # True when the reply came from .cache


# ---------- 5. The function the rest of the project uses ----------

#   instructions   the fixed text from answer.py: "You are the help desk of..."
#   prompt         the text for this question
#   fresh          True means: skip the saved reply and ask again
def ask_model(instructions, prompt, fresh=False):
    # Stop if ANSWER_WITH is something we don't know. raise is throw in JavaScript.
    #   ANSWER_WITH is 'nobody'. Use one of: claude-code, openai.
    if PROVIDER not in MODELS:
        raise ModelError(f"ANSWER_WITH is '{PROVIDER}'. Use one of: {', '.join(MODELS)}.")

    # Look up the model:   "claude-haiku-5-5"
    model = MODELS[PROVIDER]

    # Make the fingerprint of this exact request. From the inside out:
    #   json.dumps([...])    puts model, instructions and prompt into one text
    #   .encode()            turns the text into bytes, because sha256 needs bytes
    #   sha256().hexdigest() makes the fingerprint:   "c46ed36c8b67..."
    # Change one letter anywhere and the fingerprint is completely different:   "986bcefc90e1..."
    key = hashlib.sha256(json.dumps([model, instructions, prompt]).encode()).hexdigest()

    # The file where this reply is saved, or will be:   .cache/llm/c46ed36c8b67....json
    path = CACHE / f"{key}.json"

    # Asked before, and no fresh reply wanted? Then we are done, and the model isn't called.
    if path.exists() and not fresh:
        # From the inside out:
        #   json.loads(path.read_text())    reads the file back into a dict
        #   {**that, "saved": True}         copies it and sets saved, like { ...that, saved: true }
        #   Reply(**dict)                   uses the dict as named values: Reply(text=..., model=...)
        return Reply(**{**json.loads(path.read_text()), "saved": True})

    # Choose the function that asks the model. There are no ( ) after the names, so nothing runs yet.
    # In JavaScript: const call = PROVIDER === "openai" ? _ask_openai : _ask_claude_code
    call = _ask_openai if PROVIDER == "openai" else _ask_claude_code

    # Now run the chosen function. This is the slow part: the model writes its answer.
    reply = call(model, instructions, prompt)

    # Make the folder .cache/llm.
    #   parents=True    also make .cache if it is missing
    #   exist_ok=True   no error if the folder is already there
    CACHE.mkdir(parents=True, exist_ok=True)

    # Save the reply as JSON:   {"text": "A tent for...", "model": "claude-haiku-5-5", ...}
    path.write_text(json.dumps(asdict(reply)))

    # Give it to answer.py.
    return reply


# ---------- 6. Way A: ask OpenAI (only used when ANSWER_WITH=openai) ----------

# The _ at the start of a name is a habit that means "only for use inside this file".
def _ask_openai(model, instructions, prompt):
    # Without a key there is no point in trying.
    if not os.environ.get("OPENAI_API_KEY"):
        raise ModelError("No OPENAI_API_KEY found. Add it to project/.env and run again.")

    # Imported here and not at the top, so you don't need this package unless you use OpenAI.
    import openai

    try:
        # OpenAI() makes a client, which finds OPENAI_API_KEY by itself.
        # .responses.create(...) sends the request over the internet and waits for the reply.
        r = openai.OpenAI().responses.create(
            # Which model should answer.
            model=model,
            # Who the model is and how it should answer.
            instructions=instructions,
            # The text for this question.
            input=prompt,
            # Think only a little before answering: faster and cheaper.
            reasoning={"effort": "low"},
            # The most it may write, thinking included. A limit on cost.
            max_output_tokens=4000,
        )
    # Turn OpenAI's errors into our ModelError with a clear message.
    # Python uses the first "except" that fits, so the special cases come before the general one.
    # The key is wrong:
    except openai.AuthenticationError:
        raise ModelError("OpenAI rejected the key in project/.env.")
    # Too many requests, or no money left:
    except openai.RateLimitError as e:
        raise ModelError(f"OpenAI refused the call: rate limit or no credit left. {e}")
    # Anything else that went wrong with the call:
    except openai.APIError as e:
        raise ModelError(f"OpenAI call failed: {e}")

    # The call worked, but is the answer complete? It may have hit the limit above, or be empty.
    if r.status != "completed" or not r.output_text:
        raise ModelError(f"OpenAI gave no full answer (status: {r.status}).")

    # Put the useful parts into our own Reply, so the rest of the project never sees OpenAI's format.
    return Reply(r.output_text, model, r.usage.input_tokens, r.usage.output_tokens)


# ---------- 7. Way B: ask through Claude Code (the default) ----------

# Runs the claude command on your computer, as if you typed it. It uses your login, so no key is needed.
def _ask_claude_code(model, instructions, prompt):
    # The command as a list, one item per word. In the terminal it would look like:
    #   claude -p --model claude-haiku-5-5 --output-format json --system-prompt "You are..." ...
    #
    #   -p                         answer once and exit, instead of opening a chat
    #   --output-format json       reply as JSON, so this program can read it
    #   --system-prompt            use our instructions
    #   --tools ""                 no tools: it can't open files or run commands
    #   --setting-sources ""       ignore your personal Claude settings
    #   --strict-mcp-config        ignore the MCP servers you have set up
    #   --no-session-persistence   don't save this as a session
    command = ["claude", "-p", "--model", model, "--output-format", "json",
               "--system-prompt", instructions, "--tools", "", "--setting-sources", "",
               "--strict-mcp-config", "--no-session-persistence"]
    # Runs in an empty folder so no project files or settings reach the model.
    # "with" deletes the folder again afterwards.
    with tempfile.TemporaryDirectory() as empty:
        # Start the command and wait until it is done.
        #   input=prompt           the text it receives, as if piped in:   echo "..." | claude -p
        #   capture_output=True    keep what it prints, instead of showing it in your terminal
        #   text=True              give us text, not bytes
        #   cwd=empty              run it inside the empty folder
        #   timeout=120            give up after 120 seconds
        done = subprocess.run(command, input=prompt, capture_output=True, text=True,
                              cwd=empty, timeout=120)

    try:
        # stdout is what the command printed. Turn that JSON into a dict:
        #   {"result": "A tent for...", "is_error": false, "usage": {...}, ...}
        r = json.loads(done.stdout)
    # It wasn't JSON, so something went wrong. Show the first 300 characters of what it said.
    # stderr is where programs print their errors. [:300] is .slice(0, 300) in JavaScript.
    except json.JSONDecodeError:
        raise ModelError(f"Claude Code gave no reply: {(done.stderr or done.stdout)[:300]}")

    # It answered in JSON, but the JSON says that it failed.
    # r.get("x") gives None if x is missing. r["x"] would stop with an error.
    if r.get("is_error"):
        raise ModelError(f"Claude Code failed: {r.get('result')}")

    # The part with the token counts.
    u = r["usage"]

    # Claude counts what it read in three parts: new text, and text read from or written to its own cache.
    # Add the three up, and count a missing one as 0. Made-up example:   14 + 700 + 0   ->   714
    # In JavaScript: [...].map(k => u[k] || 0).reduce((a, b) => a + b, 0)
    tokens_in = sum(u.get(k) or 0 for k in
                    ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))

    # The same Reply as Way A gives, so ask_model() doesn't care which way was used.
    return Reply(r["result"], model, tokens_in, u["output_tokens"])
