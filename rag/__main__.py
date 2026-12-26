"""Command line: python -m rag ask "How many days of annual leave do I get?" """
import argparse
import sys

from rag.answer import answer
from rag.llm import ModelError
from rag.trace import emit

parser = argparse.ArgumentParser(prog="rag")
commands = parser.add_subparsers(dest="command", required=True)
ask = commands.add_parser("ask", help="ask one question")
ask.add_argument("question")
ask.add_argument("--fresh", action="store_true", help="skip saved replies")
args = parser.parse_args()

try:
    print(answer(args.question, args.fresh))
except ModelError as e:
    emit({"type": "error", "message": str(e)})
    sys.exit(f"Error: {e}")
