import sys

import pandas as pd

from common import DATA, avg_time, csv_path, save_json, save_text, size_mb


def load_clean(path):
    # amount metn kimi oxunur, vergul noqteye cevrilir, sonra float olur
    df = pd.read_csv(path, dtype={"amount": "string", "sold_at": "string"})
    df["amount"] = df["amount"].str.replace(",", ".", regex=False).astype("float64")
    return df


def read_json_lines(path):
    return pd.read_json(path, lines=True, convert_dates=False, keep_default_dates=False)


def main():
    sid = int(sys.argv[1])
    src = csv_path(sid)
    df = load_clean(src)

    paths = {
        "CSV (menbe)": src,
        "JSON Lines": DATA / f"sales_{sid}.jsonl",
        "Parquet snappy": DATA / f"sales_{sid}_snappy.parquet",
        "Parquet zstd": DATA / f"sales_{sid}_zstd.parquet",
    }
    writers = {
        "JSON Lines": lambda: df.to_json(paths["JSON Lines"], orient="records", lines=True, force_ascii=False),
        "Parquet snappy": lambda: df.to_parquet(paths["Parquet snappy"], compression="snappy", index=False),
        "Parquet zstd": lambda: df.to_parquet(paths["Parquet zstd"], compression="zstd", index=False),
    }
    full_readers = {
        "CSV (menbe)": lambda: load_clean(src),
        "JSON Lines": lambda: read_json_lines(paths["JSON Lines"]),
        "Parquet snappy": lambda: pd.read_parquet(paths["Parquet snappy"]),
        "Parquet zstd": lambda: pd.read_parquet(paths["Parquet zstd"]),
    }
    # JSON Lines-da sutun secimi yoxdur, butun fayl oxunub sonra amount goturulur
    amount_readers = {
        "CSV (menbe)": lambda: pd.read_csv(src, usecols=["amount"], dtype={"amount": "string"}),
        "JSON Lines": lambda: read_json_lines(paths["JSON Lines"])["amount"],
        "Parquet snappy": lambda: pd.read_parquet(paths["Parquet snappy"], columns=["amount"]),
        "Parquet zstd": lambda: pd.read_parquet(paths["Parquet zstd"], columns=["amount"]),
    }

    rows = []
    for name, path in paths.items():
        rec = {"format": name}
        if name in writers:
            rec["write_s"], rec["write_runs"] = avg_time(writers[name])
        else:
            rec["write_s"], rec["write_runs"] = None, None
        rec["size_mb"] = size_mb(path)
        rec["read_full_s"], rec["read_full_runs"] = avg_time(full_readers[name])
        rec["read_amount_s"], rec["read_amount_runs"] = avg_time(amount_readers[name])
        rows.append(rec)
        print(name, "hazirdir")

    csv_mb = rows[0]["size_mb"]
    lines = [
        f"Setir sayi: {len(df):,}",
        "",
        "| Format | Olcu (MB) | CSV-ye nisbet | Yazma (s) | Tam oxuma (s) | Yalniz amount (s) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        w = "-" if r["write_s"] is None else f"{r['write_s']:.3f}"
        lines.append(
            f"| {r['format']} | {r['size_mb']:.2f} | {r['size_mb'] / csv_mb:.2f}x | {w} | "
            f"{r['read_full_s']:.3f} | {r['read_amount_s']:.3f} |"
        )
    table = "\n".join(lines)
    save_json("step4.json", rows)
    save_text("step4_table.md", table)
    print(table)


if __name__ == "__main__":
    main()
