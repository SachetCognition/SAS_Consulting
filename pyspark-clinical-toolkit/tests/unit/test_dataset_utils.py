"""Unit tests for dataset utilities."""
import pytest
from src.core.dataset_utils import nobs, nvars, nvarsc, nvarsn, dsall


class TestNobs:
    def test_basic(self, spark):
        df = spark.createDataFrame([(1,), (2,), (3,)], ["id"])
        assert nobs(df) == 3

    def test_empty(self, spark):
        df = spark.createDataFrame([], "id: int")
        assert nobs(df) == 0

    def test_with_sample_adsl(self, sample_adsl):
        assert nobs(sample_adsl) == 100


class TestNvars:
    def test_basic(self, spark):
        df = spark.createDataFrame([(1, "a", 2.0)], ["id", "name", "val"])
        assert nvars(df) == 3

    def test_with_sample_adsl(self, sample_adsl):
        assert nvars(sample_adsl) == 6


class TestNvarsc:
    def test_basic(self, spark):
        df = spark.createDataFrame([(1, "a", "b")], ["id", "name", "desc"])
        assert nvarsc(df) == 2

    def test_no_strings(self, spark):
        df = spark.createDataFrame([(1, 2.0)], ["id", "val"])
        assert nvarsc(df) == 0


class TestNvarsn:
    def test_basic(self, spark):
        df = spark.createDataFrame([(1, "a", 2.0)], ["id", "name", "val"])
        assert nvarsn(df) >= 1

    def test_no_numerics(self, spark):
        df = spark.createDataFrame([("a", "b")], ["n1", "n2"])
        assert nvarsn(df) == 0


class TestDsall:
    def test_default_database(self, spark):
        result = dsall(spark, "default")
        assert isinstance(result, list)
