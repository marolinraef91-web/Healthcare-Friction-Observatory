import pytest

import make_synapse_sql as sq
import upload_azure as up


def test_list_files_mirrors_local_layout(tmp_path):
    (tmp_path / "raw").mkdir()
    (tmp_path / "raw" / "a.csv.gz").write_text("x")
    part = tmp_path / "processed" / "nhamcs" / "survey_year=2019"
    part.mkdir(parents=True)
    (part / "f.parquet").write_text("x")
    (tmp_path / "curated").mkdir()
    (tmp_path / "other").mkdir()
    (tmp_path / "other" / "ignored.txt").write_text("x")

    names = [b for _, b in up.list_files(tmp_path)]
    assert names == ["raw/a.csv.gz", "processed/nhamcs/survey_year=2019/f.parquet"]


def test_list_files_skips_missing_layers(tmp_path):
    assert up.list_files(tmp_path) == []


def test_sql_has_a_view_for_every_table():
    sql = sq.build_sql("hfstorage01")
    assert sql.count("CREATE OR ALTER VIEW") == len(sq.TABLES) == 23
    assert "https://hfstorage01.dfs.core.windows.net/healthcare-friction" in sql
    assert "COLLATE Latin1_General_100_BIN2_UTF8" in sql


def test_partitioned_tables_expose_partition_column():
    sql = sq.build_sql("hfstorage01")
    assert "processed/nhamcs/survey_year=*/*.parquet" in sql
    assert "AS survey_year" in sql and "AS activity" in sql and "AS process_kind" in sql
    assert "curated/kpi_ed_by_year/*.parquet" in sql


def test_quotes_are_escaped_inside_exec():
    stmt = sq.view_sql("curated", "dim_source", None)
    assert stmt.startswith("EXEC('CREATE OR ALTER VIEW curated.dim_source")
    assert "BULK ''curated/dim_source/*.parquet''" in stmt
    assert stmt.endswith("');")


@pytest.mark.parametrize("bad", ["My-Account", "ab", "UPPER", "x" * 25])
def test_bad_storage_account_names_rejected(bad):
    with pytest.raises(ValueError):
        sq.build_sql(bad)


class FakeHnsContainer:
    """Mimics ADLS Gen2: folders are listed as blobs and cannot be deleted
    while they still contain anything."""

    def __init__(self, names):
        self.names = set(names)

    def list_blobs(self, name_starts_with=""):
        from types import SimpleNamespace
        return [SimpleNamespace(name=n) for n in sorted(self.names) if n.startswith(name_starts_with)]

    def delete_blob(self, name):
        if any(other.startswith(name + "/") for other in self.names):
            raise RuntimeError("DirectoryIsNotEmpty")
        self.names.remove(name)


def test_delete_layer_empties_nested_folders():
    c = FakeHnsContainer([
        "raw/a.csv.gz", "processed", "processed/nhamcs", "processed/nhamcs/survey_year=2019",
        "processed/nhamcs/survey_year=2019/f.parquet", "processed/mimic",
        "processed/mimic/part-0.parquet", "curated/x/part-0.parquet"])
    assert up.delete_layer(c, "processed") == 5
    assert c.names == {"raw/a.csv.gz", "processed", "curated/x/part-0.parquet"}
