"""Unit tests for dataset comparison."""
import pytest
from src.comparison.compare_datasets import compare_datasets, compare_libs


class TestCompareDatasets:
    def test_identical_datasets(self, spark):
        df1 = spark.createDataFrame(
            [(1, "a", 10.0), (2, "b", 20.0)], ["id", "name", "val"]
        )
        df2 = spark.createDataFrame(
            [(1, "a", 10.0), (2, "b", 20.0)], ["id", "name", "val"]
        )
        result = compare_datasets(df1, df2, by=["id"])
        assert result.rows_base_only == 0
        assert result.rows_comp_only == 0
        assert result.rows_matched == 2
        assert result.summary["match_pct"] == 100.0

    def test_different_values(self, spark):
        df1 = spark.createDataFrame(
            [(1, "a", 10.0), (2, "b", 20.0)], ["id", "name", "val"]
        )
        df2 = spark.createDataFrame(
            [(1, "a", 99.0), (2, "b", 20.0)], ["id", "name", "val"]
        )
        result = compare_datasets(df1, df2, by=["id"])
        assert result.rows_matched == 2
        assert result.summary["total_diffs"] == 1

    def test_extra_rows(self, spark):
        df1 = spark.createDataFrame([(1, "a"), (2, "b")], ["id", "name"])
        df2 = spark.createDataFrame([(1, "a"), (3, "c")], ["id", "name"])
        result = compare_datasets(df1, df2, by=["id"])
        assert result.rows_base_only == 1
        assert result.rows_comp_only == 1
        assert result.rows_matched == 1

    def test_different_columns(self, spark):
        df1 = spark.createDataFrame([(1, "a")], ["id", "col1"])
        df2 = spark.createDataFrame([(1, "b")], ["id", "col2"])
        result = compare_datasets(df1, df2, by=["id"])
        assert result.var_comparison.left_only == ["col1"]
        assert result.var_comparison.right_only == ["col2"]

    def test_numeric_tolerance(self, spark):
        df1 = spark.createDataFrame([(1, 10.0000000001)], ["id", "val"])
        df2 = spark.createDataFrame([(1, 10.0000000002)], ["id", "val"])
        result = compare_datasets(df1, df2, by=["id"], tolerance=1e-8)
        assert result.summary["total_diffs"] == 0

    def test_empty_datasets(self, spark):
        df1 = spark.createDataFrame([], "id: int, name: string")
        df2 = spark.createDataFrame([], "id: int, name: string")
        result = compare_datasets(df1, df2, by=["id"])
        assert result.rows_matched == 0
        assert result.summary["match_pct"] == 100.0

    def test_no_common_non_key_vars(self, spark):
        df1 = spark.createDataFrame([(1, "a")], ["id", "col_a"])
        df2 = spark.createDataFrame([(1, "b")], ["id", "col_b"])
        result = compare_datasets(df1, df2, by=["id"])
        assert result.value_diffs is None


class TestCompareLibs:
    def test_compare_parquet_dirs(self, spark, tmp_path):
        base_path = str(tmp_path / "base")
        comp_path = str(tmp_path / "comp")

        df1 = spark.createDataFrame([(1, "a"), (2, "b")], ["id", "name"])
        df2 = spark.createDataFrame([(1, "a"), (2, "c")], ["id", "name"])

        df1.write.mode("overwrite").parquet(f"{base_path}/table1")
        df1.write.mode("overwrite").parquet(f"{comp_path}/table1")

        df2.write.mode("overwrite").parquet(f"{base_path}/table2")
        df2.write.mode("overwrite").parquet(f"{comp_path}/table2")

        results = compare_libs(spark, base_path, comp_path, by=["id"])
        assert "table1" in results
        assert "table2" in results
        assert results["table1"].summary["match_pct"] == 100.0
