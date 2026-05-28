"""Unit tests for format engine."""
import pytest
from pyspark.sql import functions as F
from src.core.format_engine import FormatCatalog


class TestFormatCatalog:
    @pytest.fixture
    def catalog(self):
        cat = FormatCatalog()
        cat.add_format("trtfmt", {1: "Drug A", 2: "Drug B", 3: "Placebo"})
        cat.add_format("$sexfmt", {"M": "Male", "F": "Female"}, other="Unknown")
        cat.add_format("agegrp", {1: "18-40", 2: "41-65", 3: ">65"})
        return cat

    def test_numeric_format(self, spark, catalog):
        df = spark.createDataFrame([(1,), (2,), (3,)], ["trt"])
        result = catalog.apply(df, "trt", "trtfmt", "trt_label")
        rows = result.orderBy("trt").collect()
        assert rows[0].trt_label == "Drug A"
        assert rows[1].trt_label == "Drug B"
        assert rows[2].trt_label == "Placebo"

    def test_character_format(self, spark, catalog):
        df = spark.createDataFrame([("M",), ("F",)], ["sex"])
        result = catalog.apply(df, "sex", "$sexfmt", "sex_label")
        rows = result.orderBy("sex").collect()
        assert rows[0].sex_label == "Female"
        assert rows[1].sex_label == "Male"

    def test_other_keyword(self, spark, catalog):
        df = spark.createDataFrame([("X",)], ["sex"])
        result = catalog.apply(df, "sex", "$sexfmt", "sex_label")
        assert result.collect()[0].sex_label == "Unknown"

    def test_missing_format_raises(self, catalog):
        with pytest.raises(KeyError):
            catalog.get_format("nonexistent")

    def test_list_formats(self, catalog):
        assert set(catalog.list_formats()) == {"trtfmt", "$sexfmt", "agegrp"}

    def test_reverse_format(self, catalog):
        rev = catalog.reverse_format("trtfmt")
        assert rev["Drug A"] == 1
        assert rev["Placebo"] == 3

    def test_apply_overwrites_column(self, spark, catalog):
        df = spark.createDataFrame([(1,)], ["trt"])
        result = catalog.apply(df, "trt", "trtfmt")
        assert "trt" in result.columns
        assert result.collect()[0].trt == "Drug A"

    def test_apply_input_reverse(self, spark, catalog):
        df = spark.createDataFrame([("Drug A",), ("Placebo",)], ["trt_label"])
        result = catalog.apply_input(df, "trt_label", "trtfmt", "trt_code")
        rows = result.orderBy("trt_label").collect()
        assert rows[0].trt_code == 1
        assert rows[1].trt_code == 3

    def test_get_format(self, catalog):
        fmt = catalog.get_format("trtfmt")
        assert fmt["mappings"][1] == "Drug A"
        assert fmt["other"] is None

    def test_add_format_with_other(self, catalog):
        fmt = catalog.get_format("$sexfmt")
        assert fmt["other"] == "Unknown"
