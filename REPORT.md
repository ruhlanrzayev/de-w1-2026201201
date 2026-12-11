# Hesabat — Hefte 1 (ID: 2026201201)

## Data
- Fayl: `sales_2026201201.csv`, 910,719 setir (header xaric), 37.22 MB.
- Generatorun formulu ile gozlenen setir sayi: 910,719 — uygundur.

## Generatorla emal (addim 3)
- Muddet: 0.75 s, tracemalloc pik: 0.188 MB.
- Umumi mebleg: 30,164,151.33. Kateqoriya x magaza cedveli: `results/step3_table.md`.

## Formatlar (addim 4, her muddet 3 olcunun ortasi)
Setir sayi: 910,719

| Format | Olcu (MB) | CSV-ye nisbet | Yazma (s) | Tam oxuma (s) | Yalniz amount (s) |
|---|---:|---:|---:|---:|---:|
| CSV (menbe) | 37.22 | 1.00x | - | 0.274 | 0.127 |
| JSON Lines | 80.20 | 2.16x | 1.177 | 1.860 | 1.812 |
| Parquet snappy | 7.01 | 0.19x | 3.858 | 5.615 | 0.005 |
| Parquet zstd | 4.32 | 0.12x | 0.184 | 0.026 | 0.006 |

## Uc usul (addim 5)
| Usul | Orta muddet (s) | RSS pik (MB) | tracemalloc pik (MB) | Generatordan max ferq | 2 reqemle eynidir? |
|---|---:|---:|---:|---:|---|
| generator | 0.843 | 95.5 | 0.19 | 0.00e+00 | beli |
| pandas_chunks | 0.403 | 133.9 | 14.01 | 1.84e-08 | beli |
| duckdb | 0.163 | 172.4 | 0.03 | 1.70e-08 | beli |

## (a) Hansi format en semerelidir
Parquet zstd en kicik fayldir: 4.32 MB, CSV-den 8.6 defe kicik.
Parquet snappy 7.01 MB-dir, yazmasi 3.858 s, zstd ise 0.184 s.
Yalniz amount sutununu oxumaq Parquet zstd-de 0.006 s, CSV-de 0.127 s, JSON Lines-da 1.812 s cekir.
JSON Lines en boyuk (80.20 MB, CSV-den 2.16 defe boyuk), cunki her setirde butun sutun adlari tekrar yazilir; Parquet ise sutun-sutun saxlayir, tekrarlanan deyerleri (category, store) lugetle kodlayir ve sixisdirir.
Netice: saxlama ve analitik oxuma ucun Parquet zstd, yazma suretinin daha vacib oldugu hallarda Parquet snappy.

## (b) store sutununda vergul
CSV-de `Baki, Nerimanov` deyeri dirnaq icinde saxlanib: `"Bakı, Nərimanov"`. Python-un `csv.writer`-i (QUOTE_MINIMAL) icinde ayirici olan deyeri avtomatik dirnaga alir, `csv.reader`, pandas ve DuckDB dirnaq icindeki vergulu ayirici saymir. Ona gore sutunlar surusmeyib. Eyni qayda amount-dakı `"4,61"` kimi deyerlere de aiddir. Fayli `line.split(",")` ile oxusaydiq, bu setirler 5 yox 6 sahe verecekdi.

## (c) Ededde cevrilmeyen setirler
- Say: 2,804 setir (0.308%). Numuneler: 21,75, 7,37, 49,56, 3,23, 187,12.
- Sebeb: generator 0.3% ehtimalla onluq ayirici kimi noqte yerine vergul yazir (`"4,61"`), `float()` bunu qebul etmir.
- Emal: vergul noqteye cevrilib, sonra `float`-a. Duzeltmeden sonra cevrilmeyen setir qalmadi (0).
- Tesir: bu setirlerin cemi 94,290.82, umumi meblegin 0.3126%-i. Bu setirler atilsaydi, umumi mebleg bu qeder az cixacaqdi.

## Uc usulun ferqi
Generatordan max ferq: pandas 1.84e-08, DuckDB 1.70e-08. Ferq varsa, float toplama sirasindan gelir: pandas her chunk-i ayrica toplayib sonra cemleri toplayir, DuckDB ise bir nece thread-de paralel toplayir. Float toplama assosiativ deyil, ona gore son reqemler ferqlene biler. 2 onluq reqemle yuvarlaqlasdirildiqda: uc netice eynidir.
Muddet: DuckDB 0.163 s, pandas chunks 0.403 s, generator 0.843 s.
Yaddas: tracemalloc yalniz Python obyektlerini gorur, DuckDB-nin C++ yaddasini gormur (0.03 MB gosterir). Ona gore RSS de olculub: generator 95.5 MB, pandas 133.9 MB, DuckDB 172.4 MB (RSS-e kitabxanalarin yuklenmesi de daxildir).

## Maraqli meslehetler
- `wc -l`, `head -5`, `du -h`: fayli acmadan setir sayini, olcusunu ve dirnaqli deyerleri gordum.
- `DESCRIBE` (DuckDB) amount-u VARCHAR, sold_at-i DATE kimi teyin etdi; pandas amount-u ve sold_at-i metn (object/str) kimi oxudu. Hec biri amount-u eded saymadi, cunki vergullu deyerler var.
- `ParquetFile(...).metadata`: zstd faylinda 1 row group var, her sutun ucun min/max saxlanir (amount: min ve max `check_types.py` cixisinda).
