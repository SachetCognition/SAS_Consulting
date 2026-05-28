"""Unit tests for variable utilities."""
import pytest
from src.core.variable_utils import varlist, varlistc, varlistn, vartype, varlen, varlabel


class TestVarlist:
    def test_basic(self, spark):
        df = spark.createDataFrame([(1, "a")], ["id", "name"])
        assert varlist(df) == ["id", "name"]


class TestVarlistc:
    def test_basic(self, spark):
        df = spark.createDataFrame([(1, "a", 2.0)], ["id", "name", "val"])
        assert varlistc(df) == ["name"]

    def test_no_chars(self, spark):
        df = spark.createDataFrame([(1, 2)], ["a", "b"])
        assert varlistc(df) == []


class TestVarlistn:
    def test_basic(self, spark):
        df = spark.createDataFrame([(1, "a", 2.0)], ["id", "name", "val"])
        result = varlistn(df)
        assert "id" in result

    def test_no_nums(self, spark):
        df = spark.createDataFrame([("a", "b")], ["x", "y"])
        assert varlistn(df) == []


class TestVartype:
    def test_char(self, spark):
        df = spark.createDataFrame([("hello",)], ["name"])
        assert vartype(df, "name") == "C"

    def test_num(self, spark):
        df = spark.createDataFrame([(1,)], ["id"])
        assert vartype(df, "id") == "N"


class TestVarlen:
    def test_string_len(self, spark):
        df = spark.createDataFrame([("hello",), ("hi",)], ["name"])
        assert varlen(df, "name") == 5

    def test_numeric_default(self, spark):
        df = spark.createDataFrame([(1,)], ["id"])
        assert varlen(df, "id") == 8

    def test_empty_string(self, spark):
        df = spark.createDataFrame([], "name: string")
        assert varlen(df, "name") == 0


class TestVarlabel:
    def test_no_metadata(self, spark):
        df = spark.createDataFrame([(1,)], ["id"])
        assert varlabel(df, "id") == "id"
