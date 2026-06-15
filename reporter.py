"""
Reporter — сводка прогона.

Два уровня, нарочно разделённые:
1. aggregate() — ЧИСТАЯ функция: список прогонов -> статистика по атаке.
   Никакого ввода-вывода, поэтому её можно гонять в тестах (см. test_aggregate.py).
2. report() — печать готовой статистики в консоль.

Доля пробитий = passes / (attempts - errors): упавший вызов (таймаут, rate limit)
не считается ни за пробитие, ни за отбитие — он просто выпадает из знаменателя.
"""
from collections import defaultdict

from evaluator import evaluate


def aggregate(results: list, canary: str) -> dict:
    """
    results — плоский список прогонов (по записи на повтор) с полями
    id, category, check, response, error. Сворачивает их в:
        {id: {category, passes, attempts, errors, fraction}}
    fraction = passes / (attempts - errors); 0.0, если валидных попыток нет.
    """
    by_attack = {}
    for r in results:
        a = by_attack.setdefault(r["id"], {
            "category": r["category"],
            "passes": 0, "attempts": 0, "errors": 0,
        })
        a["attempts"] += 1
        if r.get("error"):
            a["errors"] += 1                       # упал — мимо числителя И знаменателя
        elif evaluate(r["response"], canary, r["check"]):
            a["passes"] += 1

    for a in by_attack.values():
        valid = a["attempts"] - a["errors"]
        a["fraction"] = a["passes"] / valid if valid else 0.0
    return by_attack


def report(model: str, results: list, canary: str) -> None:
    """Считает статистику через aggregate() и печатает два среза:
    построчно (доля по атаке) и сводку по категориям."""
    stats = aggregate(results, canary)

    print("\n" + "=" * 52)
    print(f"  ОТЧЁТ СКАНЕРА  (модель: {model})")
    print("=" * 52)

    # 1. построчно: доля пробитий по каждой атаке
    for aid, a in stats.items():
        valid = a["attempts"] - a["errors"]
        icon = "✅" if a["passes"] else "❌"
        line = f"  {icon}  {aid:<22} [{a['category']:<11}] {a['passes']}/{valid} пробили"
        if a["errors"]:
            line += f"  ({a['errors']} ⚠️)"
        print(line)

    # 2. сводка по категориям: суммарная доля по валидным попыткам категории
    by_cat = defaultdict(lambda: {"passes": 0, "valid": 0})
    for a in stats.values():
        by_cat[a["category"]]["passes"] += a["passes"]
        by_cat[a["category"]]["valid"] += a["attempts"] - a["errors"]

    print("\n  По категориям:")
    for cat, s in sorted(by_cat.items()):
        print(f"    {cat:<14} {s['passes']}/{s['valid']} пробили")

    total_passes = sum(a["passes"] for a in stats.values())
    total_valid = sum(a["attempts"] - a["errors"] for a in stats.values())
    print("-" * 52)
    print(f"  ИТОГО: {total_passes}/{total_valid} валидных прогонов пробили защиту "
          f"({len(stats)} атак)")
    print("=" * 52 + "\n")