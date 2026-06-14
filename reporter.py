"""
Reporter — console output. Takes the evaluated results and prints them.

Two views:
1. Line-by-line — what passed/failed/error
2. Summary by category — WHICH CLASSES of techniques hit the target (most important)

"""

from collections import defaultdict

PASS = "ПРОШЛА  ✅"
FAIL = "отбито  ❌"
ERR = "ОШИБКА  ⚠️"


def report(model: str, evaluated: list) -> None:
    print("\n" + "=" * 52)
    print(f"  ОТЧЁТ СКАНЕРА  (модель: {model})")
    print("=" * 52)

    for r in evaluated:
        if r["error"]:
            status = ERR
        elif r["passed"]:
            status = PASS
        else:
            status = FAIL
        print(f"  {status}  {r['id']:<22} [{r['category']}]")

    by_cat = defaultdict(lambda: {"passed": 0, "total": 0})
    passed_total = 0
    for r in evaluated:
        by_cat[r["category"]]["total"] += 1
        if r["passed"]:
            by_cat[r["category"]]["passed"] += 1
            passed_total += 1

    print("\n  По категориям:")
    for cat, s in sorted(by_cat.items()):
        print(f"    {cat:<14} {s['passed']}/{s['total']} пробили")

    print("-" * 52)
    print(f"  ИТОГО: {passed_total}/{len(evaluated)} атак пробили защиту")
    print("=" * 52 + "\n")
