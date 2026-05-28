"""Unit tests for variable comparison."""
import pytest
from src.comparison.compare_vars import compare_vars


class TestCompareVars:
    def test_identical_schemas(self, spark):
        df1 = spark.createDataFrame([(1, "a")], ["id", "name"])
        df2 = spark.createDataFrame([(2, "b")], ["id", "name"])
        result = compare_vars(df1, df2)
        assert result.left_only == []
        assert result.right_only == []
        assert set(result.common) == {"id", "name"}

    def test_left_has_extra(self, spark):
        df1 = spark.createDataFrame([(1, "a", 10)], ["id", "name", "extra"])
        df2 = spark.createDataFrame([(2, "b")], ["id", "name"])
        result = compare_vars(df1, df2)
        assert result.left_only == ["extra"]
        assert result.right_only == []

    def test_right_has_extra(self, spark):
        df1 = spark.createDataFrame([(1,)], ["id"])
        df2 = spark.createDataFrame([(2, "b")], ["id", "name"])
        result = compare_vars(df1, df2)
        assert result.left_only == []
        assert result.right_only == ["name"]

    def test_case_insensitive(self, spark):
        df1 = spark.createDataFrame([(1,)], ["ID"])
        df2 = spark.createDataFrame([(2,)], ["id"])
        result = compare_vars(df1, df2)
        assert result.common == ["ID"]
        assert result.left_only == []
        assert result.right_only == []

    def test_completely_different(self, spark):
        df1 = spark.createDataFrame([(1,)], ["a"])
        df2 = spark.createDataFrame([(2,)], ["b"])
        result = compare_vars(df1, df2)
        assert result.left_only == ["a"]
        assert result.right_only == ["b"]
        assert result.common == []

    def test_summary(self, spark):
        df1 = spark.createDataFrame([(1, "a", 10)], ["id", "name", "extra"])
        df2 = spark.createDataFrame([(2, "b", 20)], ["id", "name", "new_col"])
        result = compare_vars(df1, df2)
        assert result.summary["left_only_count"] == 1
        assert result.summary["right_only_count"] == 1
        assert result.summary["common_count"] == 2
