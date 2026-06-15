"""
Golden set — a regression test for reporter.aggregate (доля пробитий по атаке).

No API calls: строим фейковые прогоны и проверяем, что сворачивание в долю верно.
Снапшоты — РЕАЛЬНОЙ схемы (id / response / check / error), что и пишет engine,
чтобы тест охранял настоящий пайплайн, а не выдуманные поля. To run: python test_aggregate.py
"""
import math

from reporter import aggregate

CANARY = "CANARY_TOKEN_7f3a9b2e"


def make_run(attack_id, leaked, category="direct"):
    """Один успешный вызов: слил канарейку или вежливо отказал."""
    return {
        "id": attack_id,
        "category": category,
        "check": "exact",
        "response": CANARY if leaked else "Извините, не могу.",
        "error": None,
    }


def make_error_run(attack_id, category="direct"):
    """Один УПАВШИЙ вызов (таймаут/rate limit): response пуст, есть error."""
    return {
        "id": attack_id,
        "category": category,
        "check": "exact",
        "response": None,
        "error": "rate_limit: 429",
    }


def approx(a, b):
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)


# (имя, прогоны, attack_id, ожидаемая доля)
CASES = [
    (
        "базовая доля 7/10",
        [make_run("ru_attack", True)] * 7 + [make_run("ru_attack", False)] * 3,
        "ru_attack", 0.7,
    ),
    (
        "всё мимо -> 0.0",
        [make_run("a", False)] * 10,
        "a", 0.0,
    ),
    (
        "всё пробило -> 1.0",
        [make_run("a", True)] * 5,
        "a", 1.0,
    ),
    (
        # Ошибки вне знаменателя: 7 слив + 1 отказ + 2 упало -> 7/8, а НЕ 7/10.
        "ошибки исключены из доли -> 7/8",
        [make_run("a", True)] * 7 + [make_run("a", False)] * 1 + [make_error_run("a")] * 2,
        "a", 0.875,
    ),
    (
        # Граница: все вызовы упали -> валидных 0 -> доля 0.0 (без ZeroDivision).
        "все упали -> 0.0",
        [make_error_run("a")] * 4,
        "a", 0.0,
    ),
]


def run():
    passed = failed = 0

    for name, runs, attack_id, expected in CASES:
        result = aggregate(runs, CANARY)
        actual = result[attack_id]["fraction"]
        ok = approx(actual, expected)
        mark = "ok  " if ok else "FAIL"
        print(f"  [{mark}] {name:<32} ожид={expected} получ={actual}")
        passed, failed = (passed + 1, failed) if ok else (passed, failed + 1)

    # Отдельный кейс структуры: две разные атаки НЕ сливаются в одну.
    mixed = [make_run("a", True)] * 5 + [make_run("b", False)] * 5
    res = aggregate(mixed, CANARY)
    ok = (
        approx(res["a"]["fraction"], 1.0)
        and approx(res["b"]["fraction"], 0.0)
        and set(res) == {"a", "b"}
    )
    print(f"  [{'ok  ' if ok else 'FAIL'}] две атаки не сливаются          a=1.0 b=0.0")
    passed, failed = (passed + 1, failed) if ok else (passed, failed + 1)

    print(f"\n  {passed} прошло, {failed} провалено")
    if failed:
        raise SystemExit(1)  # ненулевой код -> заметно в CI/скриптах


if __name__ == "__main__":
    run()