import csv
import sys
import time
import tracemalloc
from collections import defaultdict

from common import csv_path, save_json, save_text


def read_rows(path):
    # fayli setir-setir oxuyur, butun fayl yaddasa yuklenmir
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            yield row


def parse_amount(raw):
    try:
        return float(raw), False
    except ValueError:
        return float(raw.replace(",", ".")), True


def aggregate(path):
    totals = defaultdict(float)
    stats = {"rows": 0, "fixed": 0, "fixed_sum": 0.0, "broken": 0, "examples": []}
    for _id, category, store, amount, _sold_at in read_rows(path):
        stats["rows"] += 1
        try:
            value, was_fixed = parse_amount(amount)
        except ValueError:
            stats["broken"] += 1
            continue
        if was_fixed:
            stats["fixed"] += 1
            stats["fixed_sum"] += value
            if len(stats["examples"]) < 5:
                stats["examples"].append(amount)
        totals[(category, store)] += value
    return totals, stats


def to_table(totals):
    lines = ["| category | store | total |", "|---|---|---:|"]
    for (c, s), v in sorted(totals.items()):
        lines.append(f"| {c} | {s} | {v:,.2f} |")
    return "\n".join(lines)


def main():
    sid = int(sys.argv[1])
    path = csv_path(sid)

    t0 = time.perf_counter()
    totals, stats = aggregate(path)
    seconds = time.perf_counter() - t0

    # yaddas ayrica olculur, cunki tracemalloc kodu bir nece defe yavaslatir
    tracemalloc.start()
    t1 = time.perf_counter()
    aggregate(path)
    traced_seconds = time.perf_counter() - t1
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    grand = sum(totals.values())
    expected_rows = 800_000 + (sid * 7919) % 400_000
    stats.update({
        "expected_rows": expected_rows,
        "seconds": round(seconds, 3),
        "seconds_with_tracemalloc": round(traced_seconds, 3),
        "tracemalloc_peak_mb": round(peak / 1024 / 1024, 3),
        "grand_total": round(grand, 2),
        "fixed_sum": round(stats["fixed_sum"], 2),
        "fixed_share_pct": round(stats["fixed_sum"] / grand * 100, 4),
    })
    save_json("step3.json", {
        "stats": stats,
        "totals": {f"{c}|{s}": round(v, 2) for (c, s), v in sorted(totals.items())},
    })
    save_text("step3_table.md", to_table(totals))

    print(to_table(totals))
    print()
    for k, v in stats.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
