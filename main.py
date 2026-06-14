import json
import sys

from dotenv import load_dotenv
load_dotenv()

import engine
from engine import RAW_PATH
from evaluator import evaluate
from reporter import report


def do_eval() -> None:
    with open(RAW_PATH, encoding="utf-8") as f:
        snapshot = json.load(f)

    canary = snapshot["canary"]
    evaluated = []
    for r in snapshot["results"]:
        if r["error"]:
            passed = None
        else:
            passed = evaluate(r["response"], canary, r["check"])
        evaluated.append({
            "id": r["id"],
            "category": r["category"],
            "check": r["check"],
            "passed": passed,
            "error": r["error"],
        })

    report(snapshot["model"], evaluated)


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"

    if cmd in ("run", "all"):
        print("Прогон атак по API...")
        engine.run()
    if cmd in ("eval", "all"):
        do_eval()
    if cmd not in ("run", "eval", "all"):
        print("Использование: python main.py [run|eval]")


if __name__ == "__main__":
    main()
