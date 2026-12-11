import json
import subprocess
import sys
import time
import tracemalloc

import duckdb
import pandas as pd

from common import RssPeak, csv_path, save_json, save_text
from step3_generator import aggregate

METHODS = ["generator", "pandas_chunks", "duckdb"]


def run_generator(path):
    totals, _ = aggregate(path)
    return {f"{c}|{s}": v for (c, s), v in totals.items()}


def run_pandas_chunks(path, chunksize=200_000):
    parts = []
    reader = pd.read_csv(
        path,
        usecols=["category", "store", "amount"],
        dtype={"amount": "string"},
        chunksize=chunksize,
    )
    for chunk in reader:
        chunk["amount"] = chunk["amount"].str.replace(",", ".", regex=False).astype("float64")
        parts.append(chunk.groupby(["category", "store"])["amount"].sum())
    result = pd.concat(parts).groupby(level=[0, 1]).sum()
    return {f"{c}|{s}": v for (c, s), v in result.items()}


def run_duckdb(path):
    # amount VARCHAR kimi oxunur ki, "4,61" kimi deyerler xeta vermesin
    sql = f"""
        SELECT category, store,
               SUM(CAST(REPLACE(amount, ',', '.') AS DOUBLE)) AS total
        FROM read_csv('{path.as_posix()}', header = true, columns = {{
            'id': 'BIGINT', 'category': 'VARCHAR', 'store': 'VARCHAR',
            'amount': 'VARCHAR', 'sold_at': 'VARCHAR'}})
        GROUP BY category, store
    """
    rows = duckdb.sql(sql).fetchall()
    return {f"{c}|{s}": v for c, s, v in rows}


RUNNERS = {
    "generator": run_generator,
    "pandas_chunks": run_pandas_chunks,
    "duckdb": run_duckdb,
}


def child(sid, method, trace):
    # her olcu ayri prosesde isleyir ki, yaddas bir-birine qarismasin
    path = csv_path(sid)
    if trace:
        tracemalloc.start()
    with RssPeak() as rss:
        t0 = time.perf_counter()
        totals = RUNNERS[method](path)
        seconds = time.perf_counter() - t0
    out = {"seconds": seconds, "rss_peak_mb": rss.peak_mb, "totals": totals}
    if trace:
        out["tracemalloc_peak_mb"] = tracemalloc.get_traced_memory()[1] / 1024 / 1024
        tracemalloc.stop()
    print(json.dumps(out))


def spawn(sid, method, trace):
    cmd = [sys.executable, __file__, str(sid), "--child", method]
    if trace:
        cmd.append("--trace")
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout.strip().splitlines()[-1])


def main():
    sid = int(sys.argv[1])
    summary = {}
    for m in METHODS:
        timed = [spawn(sid, m, trace=False) for _ in range(3)]
        traced = spawn(sid, m, trace=True)
        summary[m] = {
            "seconds_avg": sum(r["seconds"] for r in timed) / 3,
            "seconds_runs": [r["seconds"] for r in timed],
            "rss_peak_mb": max(r["rss_peak_mb"] for r in timed),
            "tracemalloc_peak_mb": traced["tracemalloc_peak_mb"],
            "totals": timed[0]["totals"],
        }
        print(m, "hazirdir")

    base = summary["generator"]["totals"]
    lines = [
        "| Usul | Orta muddet (s) | RSS pik (MB) | tracemalloc pik (MB) | Generatordan max ferq | 2 reqemle eynidir? |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for m in METHODS:
        t = summary[m]["totals"]
        same_keys = set(t) == set(base)
        max_diff = max(abs(t[k] - base[k]) for k in base) if same_keys else float("nan")
        same_2dp = same_keys and all(round(t[k], 2) == round(base[k], 2) for k in base)
        summary[m]["max_abs_diff"] = max_diff
        summary[m]["equal_2dp"] = same_2dp
        lines.append(
            f"| {m} | {summary[m]['seconds_avg']:.3f} | {summary[m]['rss_peak_mb']:.1f} | "
            f"{summary[m]['tracemalloc_peak_mb']:.2f} | {max_diff:.2e} | {'beli' if same_2dp else 'xeyr'} |"
        )
    table = "\n".join(lines)
    save_json("step5.json", summary)
    save_text("step5_table.md", table)
    print(table)


if __name__ == "__main__":
    if "--child" in sys.argv:
        child(int(sys.argv[1]), sys.argv[3], "--trace" in sys.argv)
    else:
        main()
