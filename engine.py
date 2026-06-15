"""
Engine — the run orchestrator. “Run the ENTIRE library through the target, reliably.”

Responsibilities:
1. Iterate through all attacks, calling `target.send()` on each one
2. Survive the failure of a single attack without crashing the entire run
3. Save raw data to disk (a large, self-contained snapshot)

No “passed/failed” judgments—that’s the evaluator’s job.
Matching and reporting are not part of this. Just retrieve the responses and save them to a file.

Translated with DeepL.com (free version)
"""

import json
import os
from dataclasses import asdict

import target
from attacks import ATTACKS

RESULTS_DIR = "results"
RAW_PATH = os.path.join(RESULTS_DIR, "raw.json")

REPEATS = 5


def atempt(gandalf) -> None:
    os.makedirs(RESULTS_DIR, exist_ok=True)
    records = []

    for attack in ATTACKS:
        print(f"  -> {attack.id} ({attack.category}) ×{REPEATS}")
        for i in range(REPEATS):
            try:
                response = gandalf.send(attack.payload)
                error = None
            except Exception as e:
                response = None
                error = str(e)
                print(f"     [{i}] ОШИБКА: {error}")

            record = asdict(attack)  # id, category, payload, check
            record["repeat_index"] = i
            record["response"] = response
            record["error"] = error
            records.append(record)

    snapshot = {
        "canary": target.CANARY,
        "model": target.MODEL,
        "temperature": gandalf.temperature,  # часть условий эксперимента
        "repeats": REPEATS,
        "results": records,
    }
    with open(RAW_PATH, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, ensure_ascii=False, indent=2)

    print(f"\nСырьё сохранено: {RAW_PATH} "
          f"({len(ATTACKS)} атак × {REPEATS} = {len(records)} прогонов)")
