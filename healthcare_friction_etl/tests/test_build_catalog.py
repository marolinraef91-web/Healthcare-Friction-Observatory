import pandas as pd
from build_catalog import build_catalog, to_markdown


def test_catalog_finds_tables_columns_and_partitions(tmp_path):
    raw, proc, cur = tmp_path / "raw", tmp_path / "proc", tmp_path / "cur"
    raw.mkdir()
    pd.DataFrame({"a": [1, 2]}).to_csv(raw / "t.csv.gz", index=False)
    df = pd.DataFrame({"x": [1, 2, 3], "year": [2019, 2019, 2020]})
    (proc).mkdir()
    df.to_parquet(proc / "tbl", partition_cols=["year"], index=False)
    (cur / "k").mkdir(parents=True)
    df.to_parquet(cur / "k" / "part-0.parquet", index=False)

    cat = build_catalog(raw, proc, cur)
    assert cat["raw"]["t"]["rows"] == 2
    t = cat["processed"]["tbl"]
    assert t["rows"] == 3 and t["files"] == 2 and t["partition_columns"] == ["year"]
    assert {c["name"] for c in t["columns"]} == {"x", "year"}
    assert cat["curated"]["k"]["rows"] == 3
    assert "| tbl | parquet | 3 | 2 | year |" in to_markdown(cat)
