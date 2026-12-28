"""Command line: python -m rag ask "How many days of annual leave do I get?" """
# The line above is a docstring: text that describes the file. It does nothing when the code runs.
#
# This file is the front door. It reads what you typed, gets an answer, and prints it.
# The name __main__.py is special: "python -m rag" always runs the __main__.py inside rag/.


# ---------- 1. Bring in tools ----------

# argparse comes with Python. It turns the words you type after a command into variables.
#   You type:   python -m rag ask "What is a tent?" --fresh
#   You get:    args.question = "What is a tent?"   and   args.fresh = True
# It also writes the help text and the error messages for you.
import argparse

# sys comes with Python too. It lets your program talk to the Python that is running it.
#   sys.argv     the words typed in the terminal   (process.argv in Node)
#   sys.exit()   stop the program now              (process.exit() in Node)
# This file only uses sys.exit(), on its last line.
import sys

# From the file rag/answer.py, take the function answer. The file and the function share a name.
# In JavaScript: import { answer } from "./answer.js"
from rag.answer import answer

# ModelError is this project's own kind of error. It means "the model gave no usable reply",
# for example because the OpenAI key is missing.
from rag.llm import ModelError

# emit() sends a message to the course page. In your terminal it does nothing.
from rag.trace import emit


# ---------- 2. Describe what may be typed ----------

# ArgumentParser() makes a parser: an object that holds the rules for your command. No rules yet.
# prog="rag" is the name it shows in messages, for example "usage: rag ...".
parser = argparse.ArgumentParser(prog="rag")

# add_subparsers() allows subcommands: a first word that says what to do.
# You know them from git: in "git commit" and "git push", commit and push are subcommands.
#   dest="command"   store that word as args.command, so here args.command = "ask"
#   required=True    typing no subcommand is an error:
#                    python -m rag   ->   rag: error: the following arguments are required: command
commands = parser.add_subparsers(dest="command", required=True)

# add_parser("ask") adds the subcommand "ask". It returns a new, smaller parser,
# which holds the rules for whatever comes after the word ask.
# help="..." is the description shown by: python -m rag --help
ask = commands.add_parser("ask", help="ask one question")

# add_argument("question") adds a value that must be there. No dashes means it goes by position:
# the text after "ask" becomes args.question.
#   python -m rag ask   ->   rag ask: error: the following arguments are required: question
ask.add_argument("question")

# Two dashes make it optional, and it has a name instead of a fixed position.
# action="store_true" makes it an on/off switch that takes no value:
#   ask "What is a tent?"            ->   args.fresh = False
#   ask "What is a tent?" --fresh    ->   args.fresh = True
ask.add_argument("--fresh", action="store_true", help="skip saved replies")

# parse_args() is where it happens: it reads what you typed and checks it against the rules above.
#   Correct:  it returns one object, Namespace(command='ask', question='What is a tent?', fresh=False)
#   Wrong:    it prints the error and stops the program here, so nothing below runs.
args = parser.parse_args()


# ---------- 3. Get the answer and print it ----------

# try means: run this, and if it fails, look for a matching "except" below. Same as try in JavaScript.
try:
    # Read this from the inside out:
    #   1. answer("What is a tent?", False) runs the whole pipeline in rag/answer.py and returns a text
    #   2. print(...) shows that text in the terminal, like console.log()
    print(answer(args.question, args.fresh))

# Runs only when a ModelError happened above. "as e" names the error e, like catch (e).
# Any other kind of error is not caught here and shows Python's full error report.
except ModelError as e:
    # {...} is a dict, Python's version of a JavaScript object. str(e) is the error's message as text.
    # On the course page this shows the error. In your terminal nothing happens.
    emit({"type": "error", "message": str(e)})

    # f"Error: {e}" puts a value inside a text, like `Error: ${e}` in JavaScript.
    # sys.exit(text) prints the text and stops with exit code 1, which means "failed" (0 means "worked").
    #   Error: No OPENAI_API_KEY found. Add it to project/.env and run again.
    sys.exit(f"Error: {e}")
