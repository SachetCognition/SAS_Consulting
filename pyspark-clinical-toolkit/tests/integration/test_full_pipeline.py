"""Integration tests for the full pipeline."""
import pytest
from pathlib import Path
from pyspark.sql import functions as F

from src.core.string_utils import words, quotelst, commas, nodup
from src.core.dataset_utils import nobs, nvars, nvarsc, nvarsn
from src.core.variable_utils import varlist, varlistc, varlistn, vartype
from src.core.hash_lookup import hash_join, hash_lookup_with_default
from src.core.format_engine import FormatCatalog
from src.core.sort_utils import supasort, nodupkey
from src.comparison.compare_datasets import compare_datasets
from src.comparison.compare_vars import compare_vars
from synthetic_data.generator import ClinicalDataGenerator


@pytest.mark.integration
class TestFullPipeline:
    def test_generate_and_compare(self, spark, tmp_path):
        """Generate synthetic data, write, read back, and compare."""
        gen = ClinicalDataGenerator(spark, profile="small")
        output1 = str(tmp_path / "study1")
        output2 = str(tmp_path / "study2")

        gen.generate_full_study(output1)
        gen.generate_full_study(output2)

        adsl1 = spark.read.parquet(f"{output1}/adsl")
        adsl2 = spark.read.parquet(f"{output2}/adsl")

        assert nobs(adsl1) == 1000
        assert nobs(adsl2) == 1000
        assert nvars(adsl1) == nvars(adsl2)

        result = compare_vars(adsl1, adsl2)
        assert result.left_only == []
        assert result.right_only == []

    def test_hash_join_with_formats(self, spark, sample_adsl):
        """Test hash join combined with format application."""
        catalog = FormatCatalog()
        catalog.add_format("sexfmt", {"M": "Male", "F": "Female"}, other="Unknown")

        lookup = spark.createDataFrame(
            [("Drug A", "Active"), ("Drug B", "Active"), ("Placebo", "Control")],
            ["trt01p", "trt_type"],
        )

        result = hash_join(
            sample_adsl, lookup, key_vars=["trt01p"], data_vars=["trt_type"]
        )
        result = catalog.apply(result, "sex", "sexfmt", "sex_label")

        assert "trt_type" in result.columns
        assert "sex_label" in result.columns
        assert nobs(result) == 100

    def test_sort_and_dedup_pipeline(self, spark, sample_adsl):
        """Test sorting then deduplication."""
        doubled = sample_adsl.union(sample_adsl)
        assert nobs(doubled) == 200

        sorted_df = supasort(doubled, by=["usubjid"])
        deduped = nodupkey(sorted_df, by=["usubjid"])
        assert nobs(deduped) == 100

    def test_string_utils_pipeline(self):
        """Test chaining string utilities."""
        var_str = "age sex age race sex weight"
        unique_vars = nodup(var_str)
        assert words(unique_vars) == 4

        var_list = unique_vars.split()
        quoted = quotelst(var_list)
        assert len(quoted) == 4
        assert quoted[0] == '"age"'

        csv = commas(var_list)
        assert csv == "age, sex, race, weight"
