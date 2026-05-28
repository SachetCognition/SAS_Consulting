"""Shared test fixtures."""
import pytest
from pyspark.sql import SparkSession


@pytest.fixture(scope="session")
def spark():
    """Create a shared SparkSession for all tests."""
    session = (
        SparkSession.builder.master("local[*]")
        .appName("ClinicalToolkitTests")
        .config("spark.driver.memory", "4g")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.default.parallelism", "4")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    yield session
    session.stop()


@pytest.fixture
def sample_adsl(spark):
    """Small sample ADSL for unit tests."""
    from pyspark.sql import functions as F

    return spark.range(100).select(
        F.concat(F.lit("SUBJ"), F.lpad(F.col("id").cast("string"), 4, "0")).alias("usubjid"),
        F.element_at(
            F.array(F.lit("Drug A"), F.lit("Drug B"), F.lit("Placebo")),
            (F.col("id") % 3 + 1).cast("int"),
        ).alias("trt01p"),
        (F.col("id") % 3 + 1).alias("trt01pn"),
        (F.rand() * 50 + 18).cast("int").alias("age"),
        F.when(F.col("id") % 2 == 0, "M").otherwise("F").alias("sex"),
        F.lit("Y").alias("saffl"),
    )


@pytest.fixture
def sample_adlbc(spark, sample_adsl):
    """Small sample ADLBC for unit tests."""
    from pyspark.sql import functions as F

    visits = spark.range(5).select(
        (F.col("id") + 1).alias("avisitn"),
        F.concat(F.lit("Week "), (F.col("id") + 1).cast("string")).alias("avisit"),
        (F.col("id") + 1).alias("atptn"),
        F.concat(F.lit("TP "), (F.col("id") + 1).cast("string")).alias("atpt"),
    )
    params = spark.createDataFrame(
        [
            ("ALB", "Albumin"),
            ("ALP", "Alkaline Phosphatase"),
            ("ALT", "Alanine Aminotransferase"),
        ],
        ["paramcd", "param"],
    )

    base = (
        sample_adsl.select("usubjid", "trt01p", "trt01pn")
        .crossJoin(F.broadcast(visits))
        .crossJoin(F.broadcast(params))
    )

    return (
        base.withColumn("aval", F.rand() * 50 + 60)
        .withColumn("base", F.rand() * 50 + 60)
        .withColumn("chg", F.col("aval") - F.col("base"))
        .withColumn("anrlo", F.lit(55.0))
        .withColumn("anrhi", F.lit(120.0))
    )
