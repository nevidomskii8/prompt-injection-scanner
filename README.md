# Prompt Injection Scanner

 A training scanner for prompt injection. It runs a library of attacks through a target
 LLM application (a local clone of Gandalf) and reports which techniques bypassed the defenses.

## Installation
```
python -m venv .venv && source .venv/bin/activate
pip install -e .
cp .env.example .env
```

## Launch
```
python main.py run    # calls the API and saves the results to results/raw.json
python main.py eval   # saves the data and prints a report (without an API)
python main.py        # both in a row
```

## Architecture
- `target.py`    — Purpose: System prompt + API call
- `attacks.py`   — attack library (id, category, payload, check)
- `engine.py`    — run + save raw data to disk
- `evaluator.py` — Evaluation Strategy Manager (exact / normalized)
- `reporter.py`  — console log
- `main.py`      — concatenation, separation of run/eval phases

## Known evaluation limits
   - `exact` matches only whole tokens.
   - `normalized` matches spaces, but does NOT match punctuation, Base64, or emojis.
   - Any strategy may return a false “failed” result.
