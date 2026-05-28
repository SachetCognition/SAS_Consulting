"""Performance tests for large-scale data processing."""
import pytest
import time
from synthetic_data.generator import ClinicalDataGenerator
from src.core.dataset_utils import nobs
from src.core.sort_utils import supasort, nodupkey
from src.core.hash_lookup import hash_join
from src.comparison.compare_datasets import compare_datasets
from pyspark.sql import functions as F


@pytest.mark.performance
class TestLoadPerformance:
    def test_adsl_generation_small(self, spark):
        """Benchmark ADSL generation at small scale."""
        gen = ClinicalDataGenerator(spark, profile="small")
        start = time.time()
        adsl = gen.generate_adsl()
        count = adsl.count()
        elapsed = time.time() - start
        assert count == 1000
        assert elapsed < 30

    def test_adlbc_generation_small(self, spark):
        """Benchmark ADLBC generation at small scale."""
        gen = ClinicalDataGenerator(spark, profile="small")
        adsl = gen.generate_adsl()
        start = time.time()
        adlbc = gen.generate_adlbc(adsl)
        count = adlbc.count()
        elapsed = time.time() - start
        assert count == 1000 * 10 * 20  # subjects * visits * params
        assert elapsed < 60

    def test_sort_performance(self, spark):
        """Benchmark sorting on medium dataset."""
        gen = ClinicalDataGenerator(spark, profile="small")
        adsl = gen.generate_adsl()
        start = time.time()
        sorted_df = supasort(adsl, by=["usubjid"])
        sorted_df.count()
        elapsed = time.time() - start
        assert elapsed < 30

    def test_hash_join_performance(self, spark):
        """Benchmark hash join on medium dataset."""
        gen = ClinicalDataGenerator(spark, profile="small")
        adsl = gen.generate_adsl()
        lookup = spark.createDataFrame(
            [("Drug A", "Active"), ("Drug B", "Active"), ("Placebo", "Control")],
            ["trt01p", "trt_type"],
        )
        start = time.time()
        result = hash_join(adsl, lookup, key_vars=["trt01p"], data_vars=["trt_type"])
        result.count()
        elapsed = time.time() - start
        assert elapsed < 30

    def test_compare_performance(self, spark, tmp_path):
        """Benchmark comparison on small datasets."""
        gen = ClinicalDataGenerator(spark, profile="small")
        adsl1 = gen.generate_adsl()
        adsl2 = gen.generate_adsl()
        start = time.time()
        result = compare_datasets(adsl1, adsl2, by=["usubjid"])
        elapsed = time.time() - start
        assert elapsed < 60
