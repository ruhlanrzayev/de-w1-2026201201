# Qerar jurnali

## 1. Vergullu amount deyerleri: atmaq yox, duzeltmek
- Secim: `"4,61"` kimi deyerlerde vergulu noqteye cevirib `float`-a cevirdim.
- Redd edilen: bu setirleri atmaq (skip).
- Sebeb: menim datamda bu setirler 2804 dene idi ve cemi 94 290.82, yeni umumi meblegin 0.31%-i. Bunlar sehv data deyil, sadece onluq ayirici ferqlidir. Atsaydim, her kateqoriya x magaza cemi asagi cixacaqdi. Duzeltmeden sonra cevrilmeyen setir qalmadi.

## 2. Vaxt ve yaddas ayri olculur
- Secim: muddet tracemalloc olmadan olculur, yaddas ayrica bir islemede tracemalloc ile.
- Redd edilen: muddeti ve yaddasi eyni islemede olcmek.
- Sebeb: tracemalloc her obyekt ayrilmasini izleyir ve kodu yavaslatir. Menim komputerimde generator tracemalloc ile 2.62 s, onsuz 0.75 s cekdi (3.5 defe yavas). Bundan elave, tracemalloc DuckDB-nin C++ yaddasini gormur (cemi 0.03 MB gosterdi), ona gore RSS de olcdum ve her olcunu ayri prosesde isletdim ki, evvelki usulun yaddasi qarismasin.

## 3. Formatlarda butun sutunlar eyni tipde
- Secim: sold_at butun formatlarda metn kimi saxlanir, amount float64.
- Redd edilen: Parquet-de sold_at-i date tipine cevirmek.
- Sebeb: muqayise eyni mentiqi data uzerinde olmalidir. sold_at date olsaydi, Parquet-in ustunluyu formatdan deyil, tip deyisikliyinden de gelerdi. Bu sertle Parquet zstd yene CSV-den 8.61 defe kicik cixdi (4.32 MB vs 37.22 MB).

## 4. Fayli csv.reader ile oxumaq, split(",") ile yox
- Secim: `csv.reader`.
- Redd edilen: `line.split(",")` (daha sade ve bir az suretli).
- Sebeb: store sutununda `"Bakı, Nərimanov"` var. split ile bu setirler 6 sahe verir ve amount yerine "Nərimanov" duser.