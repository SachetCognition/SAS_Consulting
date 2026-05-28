"""Synthetic clinical data generator for performance testing."""
from pyspark.sql import SparkSession, DataFrame, functions as F
from pathlib import Path
import argparse
import logging

logger = logging.getLogger(__name__)

SCALE_PROFILES = {
    "small": {"subjects": 1_000, "visits": 10, "params": 20},
    "medium": {"subjects": 10_000, "visits": 20, "params": 50},
    "large": {"subjects": 100_000, "visits": 30, "params": 100},
    "enterprise": {"subjects": 1_000_000, "visits": 40, "params": 200},
}


class ClinicalDataGenerator:
    def __init__(self, spark: SparkSession, profile: str = "large") -> None:
        self.spark = spark
        self.config = SCALE_PROFILES[profile]
        self.profile = profile

    def generate_adsl(self) -> DataFrame:
        """Generate subject-level dataset."""
        n = self.config["subjects"]
        treatments = ["Drug A", "Drug B", "Placebo"]

        df = self.spark.range(n).select(
            F.concat(
                F.lit("STUDY01-"),
                F.lpad((F.col("id") % 100 + 1).cast("string"), 3, "0"),
                F.lit("-"),
                F.lpad(F.col("id").cast("string"), 7, "0"),
            ).alias("usubjid"),
            F.element_at(
                F.array(*[F.lit(t) for t in treatments]),
                (F.col("id") % 3 + 1).cast("int"),
            ).alias("trt01p"),
            (F.col("id") % 3 + 1).alias("trt01pn"),
            (F.rand() * 50 + 18).cast("int").alias("age"),
            F.when(F.col("id") % 2 == 0, "M").otherwise("F").alias("sex"),
            F.when(F.col("id") % 5 == 0, "BLACK")
            .when(F.col("id") % 5 == 1, "WHITE")
            .when(F.col("id") % 5 == 2, "ASIAN")
            .otherwise("OTHER")
            .alias("race"),
            F.date_add(F.lit("2020-01-01"), (F.rand() * 365).cast("int")).alias("randdt"),
            F.date_add(F.lit("2020-01-15"), (F.rand() * 350).cast("int")).alias("trtsdt"),
            F.date_add(F.lit("2020-06-01"), (F.rand() * 365).cast("int")).alias("trtedt"),
            F.lit("Y").alias("saffl"),
            F.lit("Y").alias("ittfl"),
        )
        return df

    def generate_adlbc(self, adsl: DataFrame) -> DataFrame:
        """Generate lab chemistry dataset (subjects x visits x params)."""
        visits_n = self.config["visits"]
        params_n = self.config["params"]

        visits = self.spark.range(visits_n).select(
            (F.col("id") + 1).alias("avisitn"),
            F.concat(F.lit("Week "), (F.col("id") + 1).cast("string")).alias("avisit"),
        )
        params = self.spark.range(params_n).select(
            F.concat(F.lit("PARAM"), F.lpad((F.col("id") + 1).cast("string"), 3, "0")).alias(
                "paramcd"
            ),
            F.concat(F.lit("Parameter "), (F.col("id") + 1).cast("string")).alias("param"),
        )

        visits = visits.withColumn("atptn", F.col("avisitn"))
        visits = visits.withColumn(
            "atpt", F.concat(F.lit("Timepoint "), F.col("avisitn").cast("string"))
        )

        base = (
            adsl.select("usubjid", "trt01p", "trt01pn")
            .crossJoin(F.broadcast(visits))
            .crossJoin(F.broadcast(params))
        )

        result = (
            base.withColumn("base", F.rand() * 40 + 60)
            .withColumn("aval", F.col("base") + (F.rand() * 20 - 10))
            .withColumn("chg", F.col("aval") - F.col("base"))
            .withColumn("anrlo", F.lit(55.0))
            .withColumn("anrhi", F.lit(120.0))
            .withColumn("saffl", F.lit("Y"))
            .withColumn("anl01fl", F.lit("Y"))
        )

        return result

    def generate_adtte(self, adsl: DataFrame) -> DataFrame:
        """Generate time-to-event dataset."""
        return (
            adsl.select("usubjid", "trt01p", "trt01pn", "randdt", "trtsdt", "trtedt")
            .withColumn("paramcd", F.lit("TTPNRELF"))
            .withColumn("param", F.lit("TIME TO FIRST PAIN RELIEF"))
            .withColumn("startdt", F.col("randdt"))
            .withColumn("aval", (F.rand() * 100 + 1).cast("int"))
            .withColumn("cnsr", F.when(F.rand() > 0.7, 1).otherwise(0))
            .withColumn(
                "evntdesc",
                F.when(F.col("cnsr") == 0, "Pain Relief").otherwise("Censored"),
            )
        )

    def generate_full_study(self, output_path: str) -> dict[str, int]:
        """Generate all domains and write to disk."""
        Path(output_path).mkdir(parents=True, exist_ok=True)

        logger.info(f"Generating synthetic data with profile '{self.profile}': {self.config}")

        adsl = self.generate_adsl()
        adsl.write.mode("overwrite").parquet(f"{output_path}/adsl")
        adsl_count = adsl.count()
        logger.info(f"  ADSL: {adsl_count:,} rows")

        adtte = self.generate_adtte(adsl)
        adtte.write.mode("overwrite").parquet(f"{output_path}/adtte")
        adtte_count = adtte.count()
        logger.info(f"  ADTTE: {adtte_count:,} rows")

        adlbc = self.generate_adlbc(adsl)
        adlbc.repartition(50, "paramcd").write.mode("overwrite").partitionBy(
            "paramcd"
        ).parquet(f"{output_path}/adlbc")
        adlbc_count = adlbc.count()
        logger.info(f"  ADLBC: {adlbc_count:,} rows")

        logger.info(f"Total rows generated: {adsl_count + adtte_count + adlbc_count:,}")
        return {"adsl": adsl_count, "adtte": adtte_count, "adlbc": adlbc_count}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", default="large", choices=SCALE_PROFILES.keys())
    parser.add_argument("--output", default="/tmp/clinical_load_test")
    args = parser.parse_args()

    from src.orchestration.logging_setup import setup_logging

    setup_logging("INFO")

    spark = (
        SparkSession.builder.master("local[*]")
        .appName("ClinicalDataGenerator")
        .config("spark.driver.memory", "8g")
        .config("spark.sql.shuffle.partitions", "100")
        .getOrCreate()
    )

    gen = ClinicalDataGenerator(spark, profile=args.profile)
    gen.generate_full_study(args.output)
    spark.stop()
