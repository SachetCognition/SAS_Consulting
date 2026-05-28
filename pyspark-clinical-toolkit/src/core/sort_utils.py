"""Sort and deduplication utilities - replaces PROC SORT patterns."""
from pyspark.sql import DataFrame, functions as F
from pyspark.sql.window import Window


def supasort(df: DataFrame, by: list[str]) -> DataFrame:
    """Sort by specified variables that exist in the dataframe. Replaces %supasort."""
    existing_vars = [v for v in by if v in df.columns]
    if existing_vars:
        return df.orderBy(existing_vars)
    return df


def nodupkey(df: DataFrame, by: list[str]) -> DataFrame:
    """Remove duplicates by key variables (keeps first). Replaces PROC SORT NODUPKEY."""
    w = Window.partitionBy(by).orderBy(by)
    return (
        df.withColumn("_rn", F.row_number().over(w))
        .filter(F.col("_rn") == 1)
        .drop("_rn")
    )


def nodup_rows(df: DataFrame) -> DataFrame:
    """Remove exact duplicate rows. Replaces PROC SORT NODUP."""
    return df.dropDuplicates()


def chkuniq(df: DataFrame, by: list[str]) -> DataFrame:
    """Check uniqueness - return duplicate keys. Replaces %chkuniq."""
    return df.groupBy(by).count().filter(F.col("count") > 1)


def sortedby(df: DataFrame) -> list[str]:
    """Return sort order if known (from metadata). Replaces %sortedby."""
    return []
