"""Unit tests for hash lookup (broadcast join replacement)."""
import pytest
from pyspark.sql import functions as F
from src.core.hash_lookup import hash_join, hash_lookup_with_default


class TestHashJoin:
    def test_basic_lookup(self, spark):
        main = spark.createDataFrame([("Alice", 13), ("Bob", 14)], ["name", "age"])
        lookup = spark.createDataFrame([("Alice", "F"), ("Bob", "M")], ["name", "sex"])
        result = hash_join(main, lookup, key_vars=["name"], data_vars=["sex"])
        assert result.filter("name = 'Alice'").collect()[0].sex == "F"
        assert result.filter("name = 'Bob'").collect()[0].sex == "M"

    def test_missing_key_returns_null(self, spark):
        main = spark.createDataFrame([("Charlie", 15)], ["name", "age"])
        lookup = spark.createDataFrame([("Alice", "F")], ["name", "sex"])
        result = hash_join(main, lookup, key_vars=["name"], data_vars=["sex"])
        assert result.collect()[0].sex is None

    def test_duplicate_keys_uses_first(self, spark):
        main = spark.createDataFrame([("Alice", 13)], ["name", "age"])
        lookup = spark.createDataFrame([("Alice", "F"), ("Alice", "X")], ["name", "sex"])
        result = hash_join(main, lookup, key_vars=["name"], data_vars=["sex"])
        assert result.count() == 1

    def test_multiple_key_vars(self, spark):
        main = spark.createDataFrame([("A", 1, "x"), ("B", 2, "y")], ["k1", "k2", "val"])
        lookup = spark.createDataFrame([("A", 1, "found"), ("B", 3, "miss")], ["k1", "k2", "result"])
        result = hash_join(main, lookup, key_vars=["k1", "k2"], data_vars=["result"])
        rows = result.orderBy("k1").collect()
        assert rows[0].result == "found"
        assert rows[1].result is None

    def test_multiple_data_vars(self, spark):
        main = spark.createDataFrame([("A",)], ["key"])
        lookup = spark.createDataFrame([("A", "val1", "val2")], ["key", "d1", "d2"])
        result = hash_join(main, lookup, key_vars=["key"], data_vars=["d1", "d2"])
        row = result.collect()[0]
        assert row.d1 == "val1"
        assert row.d2 == "val2"

    def test_empty_main(self, spark):
        main = spark.createDataFrame([], "name: string, age: int")
        lookup = spark.createDataFrame([("Alice", "F")], ["name", "sex"])
        result = hash_join(main, lookup, key_vars=["name"], data_vars=["sex"])
        assert result.count() == 0

    def test_empty_lookup(self, spark):
        main = spark.createDataFrame([("Alice", 13)], ["name", "age"])
        lookup = spark.createDataFrame([], "name: string, sex: string")
        result = hash_join(main, lookup, key_vars=["name"], data_vars=["sex"])
        assert result.count() == 1
        assert result.collect()[0].sex is None


class TestHashLookupWithDefault:
    def test_default_applied(self, spark):
        main = spark.createDataFrame([("X",)], ["key"])
        lookup = spark.createDataFrame([("Y", "found")], ["key", "val"])
        result = hash_lookup_with_default(
            main, lookup, key_vars=["key"], data_vars=["val"], defaults={"val": "UNKNOWN"}
        )
        assert result.collect()[0].val == "UNKNOWN"

    def test_no_default_needed(self, spark):
        main = spark.createDataFrame([("Y",)], ["key"])
        lookup = spark.createDataFrame([("Y", "found")], ["key", "val"])
        result = hash_lookup_with_default(
            main, lookup, key_vars=["key"], data_vars=["val"], defaults={"val": "UNKNOWN"}
        )
        assert result.collect()[0].val == "found"
