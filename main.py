import json
import sys

from dotenv import load_dotenv
load_dotenv()

import engine
import target
from engine import RAW_PATH
from reporter import report


def do_eval() -> None:
    with open(RAW_PATH, encoding="utf-8") as f:
        snapshot = json.load(f)

    # Оценку и подсчёт долей делает reporter.aggregate; здесь только загрузка.
    report(snapshot["model"], snapshot["results"], snapshot["canary"])


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"

    if cmd in ("run", "all"):
        print("Прогон атак по API...")
        gandalf = target.build_target()
        engine.atempt(gandalf)
    if cmd in ("eval", "all"):
        do_eval()
    if cmd not in ("run", "eval", "all"):
        print("Использование: python main.py [run|eval]")


if __name__ == "__main__":
    main()
