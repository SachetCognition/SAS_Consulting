"""Dataset metadata utilities - replaces Roland's dataset inspection macros."""
from pyspark.sql import DataFrame, SparkSession
from pyspark.sql.types import StringType, NumericType


def nobs(df: DataFrame) -> int:
    """Count observations. Replaces %nobs."""
    return df.count()


def nvars(df: DataFrame) -> int:
    """Count all variables. Replaces %nvars."""
    return len(df.columns)


def nvarsc(df: DataFrame) -> int:
    """Count character variables. Replaces %nvarsc."""
    return sum(1 for f in df.schema.fields if isinstance(f.dataType, StringType))


def nvarsn(df: DataFrame) -> int:
    """Count numeric variables. Replaces %nvarsn."""
    return sum(1 for f in df.schema.fields if isinstance(f.dataType, NumericType))


def dsall(spark: SparkSession, database: str = "default") -> list[str]:
    """List all datasets in a database/catalog. Replaces %dsall."""
    tables = spark.catalog.listTables(database)
    return [t.name for t in tables]
