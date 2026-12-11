import json
import sys

from common import RESULTS, ROOT, csv_path, size_mb


def load(name):
    with open(RESULTS / name, encoding="utf-8") as f:
        return json.load(f)


def main():
    sid = int(sys.argv[1])
    s3 = load("step3.json")["stats"]
    s4 = {r["format"]: r for r in load("step4.json")}
    s5 = load("step5.json")
    t4 = (RESULTS / "step4_table.md").read_text(encoding="utf-8")
    t5 = (RESULTS / "step5_table.md").read_text(encoding="utf-8")

    csv_ = s4["CSV (menbe)"]
    js = s4["JSON Lines"]
    sn = s4["Parquet snappy"]
    zs = s4["Parquet zstd"]
    g, p, d = s5["generator"], s5["pandas_chunks"], s5["duckdb"]

    report = f"""# Hesabat — Hefte 1 (ID: {sid})

## Data
- Fayl: `sales_{sid}.csv`, {s3['rows']:,} setir (header xaric), {size_mb(csv_path(sid)):.2f} MB.
- Generatorun formulu ile gozlenen setir sayi: {s3['expected_rows']:,} — {'uygundur' if s3['rows'] == s3['expected_rows'] else 'UYGUN DEYIL'}.

## Generatorla emal (addim 3)
- Muddet: {s3['seconds']} s, tracemalloc pik: {s3['tracemalloc_peak_mb']} MB.
- Umumi mebleg: {s3['grand_total']:,.2f}. Kateqoriya x magaza cedveli: `results/step3_table.md`.

## Formatlar (addim 4, her muddet 3 olcunun ortasi)
{t4}

## Uc usul (addim 5)
{t5}

## (a) Hansi format en semerelidir
Parquet zstd en kicik fayldir: {zs['size_mb']:.2f} MB, CSV-den {csv_['size_mb'] / zs['size_mb']:.1f} defe kicik.
Parquet snappy {sn['size_mb']:.2f} MB-dir, yazmasi {sn['write_s']:.3f} s, zstd ise {zs['write_s']:.3f} s.
Yalniz amount sutununu oxumaq Parquet zstd-de {zs['read_amount_s']:.3f} s, CSV-de {csv_['read_amount_s']:.3f} s, JSON Lines-da {js['read_amount_s']:.3f} s cekir.
JSON Lines en boyuk ({js['size_mb']:.2f} MB, CSV-den {js['size_mb'] / csv_['size_mb']:.2f} defe boyuk), cunki her setirde butun sutun adlari tekrar yazilir; Parquet ise sutun-sutun saxlayir, tekrarlanan deyerleri (category, store) lugetle kodlayir ve sixisdirir.
Netice: saxlama ve analitik oxuma ucun Parquet zstd, yazma suretinin daha vacib oldugu hallarda Parquet snappy.

## (b) store sutununda vergul
CSV-de `Baki, Nerimanov` deyeri dirnaq icinde saxlanib: `"Bakı, Nərimanov"`. Python-un `csv.writer`-i (QUOTE_MINIMAL) icinde ayirici olan deyeri avtomatik dirnaga alir, `csv.reader`, pandas ve DuckDB dirnaq icindeki vergulu ayirici saymir. Ona gore sutunlar surusmeyib. Eyni qayda amount-dakı `"4,61"` kimi deyerlere de aiddir. Fayli `line.split(",")` ile oxusaydiq, bu setirler 5 yox 6 sahe verecekdi.

## (c) Ededde cevrilmeyen setirler
- Say: {s3['fixed']:,} setir ({s3['fixed'] / s3['rows'] * 100:.3f}%). Numuneler: {', '.join(s3['examples'])}.
- Sebeb: generator 0.3% ehtimalla onluq ayirici kimi noqte yerine vergul yazir (`"4,61"`), `float()` bunu qebul etmir.
- Emal: vergul noqteye cevrilib, sonra `float`-a. Duzeltmeden sonra cevrilmeyen setir qalmadi ({s3['broken']}).
- Tesir: bu setirlerin cemi {s3['fixed_sum']:,.2f}, umumi meblegin {s3['fixed_share_pct']}%-i. Bu setirler atilsaydi, umumi mebleg bu qeder az cixacaqdi.

## Uc usulun ferqi
Generatordan max ferq: pandas {p['max_abs_diff']:.2e}, DuckDB {d['max_abs_diff']:.2e}. Ferq varsa, float toplama sirasindan gelir: pandas her chunk-i ayrica toplayib sonra cemleri toplayir, DuckDB ise bir nece thread-de paralel toplayir. Float toplama assosiativ deyil, ona gore son reqemler ferqlene biler. 2 onluq reqemle yuvarlaqlasdirildiqda: {'uc netice eynidir' if p['equal_2dp'] and d['equal_2dp'] else 'FERQ VAR, yoxla'}.
Muddet: DuckDB {d['seconds_avg']:.3f} s, pandas chunks {p['seconds_avg']:.3f} s, generator {g['seconds_avg']:.3f} s.
Yaddas: tracemalloc yalniz Python obyektlerini gorur, DuckDB-nin C++ yaddasini gormur ({d['tracemalloc_peak_mb']:.2f} MB gosterir). Ona gore RSS de olculub: generator {g['rss_peak_mb']:.1f} MB, pandas {p['rss_peak_mb']:.1f} MB, DuckDB {d['rss_peak_mb']:.1f} MB (RSS-e kitabxanalarin yuklenmesi de daxildir).

## Maraqli meslehetler
- `wc -l`, `head -5`, `du -h`: fayli acmadan setir sayini, olcusunu ve dirnaqli deyerleri gordum.
- `DESCRIBE` (DuckDB) amount-u VARCHAR, sold_at-i DATE kimi teyin etdi; pandas amount-u ve sold_at-i metn (object/str) kimi oxudu. Hec biri amount-u eded saymadi, cunki vergullu deyerler var.
- `ParquetFile(...).metadata`: zstd faylinda 1 row group var, her sutun ucun min/max saxlanir (amount: min ve max `check_types.py` cixisinda).
"""
    (ROOT / "REPORT.md").write_text(report, encoding="utf-8")
    print("REPORT.md yaradildi")


if __name__ == "__main__":
    main()
