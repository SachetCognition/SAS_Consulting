"""Unit tests for sort utilities."""
import pytest
from src.core.sort_utils import supasort, nodupkey, nodup_rows, chkuniq


class TestSupasort:
    def test_basic_sort(self, spark):
        df = spark.createDataFrame([(3,), (1,), (2,)], ["id"])
        result = supasort(df, by=["id"])
        assert [row.id for row in result.collect()] == [1, 2, 3]

    def test_nonexistent_var(self, spark):
        df = spark.createDataFrame([(1,)], ["id"])
        result = supasort(df, by=["missing_col"])
        assert result.count() == 1

    def test_mixed_existing(self, spark):
        df = spark.createDataFrame([(2, "b"), (1, "a")], ["id", "name"])
        result = supasort(df, by=["missing", "id"])
        assert result.collect()[0].id == 1


class TestNodupkey:
    def test_basic(self, spark):
        df = spark.createDataFrame(
            [(1, "a"), (1, "b"), (2, "c")], ["key", "val"]
        )
        result = nodupkey(df, by=["key"])
        assert result.count() == 2
        keys = {row.key for row in result.collect()}
        assert keys == {1, 2}

    def test_no_dups(self, spark):
        df = spark.createDataFrame([(1,), (2,), (3,)], ["key"])
        result = nodupkey(df, by=["key"])
        assert result.count() == 3

    def test_composite_key(self, spark):
        df = spark.createDataFrame(
            [(1, "a", "x"), (1, "a", "y"), (1, "b", "z")], ["k1", "k2", "val"]
        )
        result = nodupkey(df, by=["k1", "k2"])
        assert result.count() == 2


class TestNodupRows:
    def test_basic(self, spark):
        df = spark.createDataFrame([(1, "a"), (1, "a"), (2, "b")], ["id", "name"])
        result = nodup_rows(df)
        assert result.count() == 2


class TestChkuniq:
    def test_has_dups(self, spark):
        df = spark.createDataFrame(
            [(1, "a"), (1, "b"), (2, "c")], ["key", "val"]
        )
        result = chkuniq(df, by=["key"])
        assert result.count() == 1
        assert result.collect()[0].key == 1

    def test_no_dups(self, spark):
        df = spark.createDataFrame([(1,), (2,), (3,)], ["key"])
        result = chkuniq(df, by=["key"])
        assert result.count() == 0
