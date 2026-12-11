import sys

import duckdb
import pandas as pd
import pyarrow.parquet as pq

from common import DATA, csv_path


def main():
    sid = int(sys.argv[1])
    path = csv_path(sid).as_posix()

    print("DuckDB tip texmini:")
    print(duckdb.sql(f"DESCRIBE SELECT * FROM '{path}'"))

    print("pandas tip texmini (ilk 100 000 setir):")
    print(pd.read_csv(path, nrows=100_000).dtypes)

    print("pandas tip texmini (butun fayl):")
    print(pd.read_csv(path).dtypes)

    meta = pq.ParquetFile(DATA / f"sales_{sid}_zstd.parquet").metadata
    print(meta)
    rg = meta.row_group(0)
    for i in range(rg.num_columns):
        col = rg.column(i)
        print(col.path_in_schema, col.compression, col.statistics.min if col.statistics else None,
              col.statistics.max if col.statistics else None)


if __name__ == "__main__":
    main()
