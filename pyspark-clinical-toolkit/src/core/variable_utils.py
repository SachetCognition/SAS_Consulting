"""Variable-level utilities - replaces Roland's variable inspection macros."""
from pyspark.sql import DataFrame, functions as F
from pyspark.sql.types import (
    StringType,
    IntegerType,
    LongType,
    DoubleType,
    FloatType,
)


def varlist(df: DataFrame) -> list[str]:
    """Get all variable names. Replaces %varlist."""
    return df.columns


def varlistc(df: DataFrame) -> list[str]:
    """Get character variable names. Replaces %varlistc."""
    return [f.name for f in df.schema.fields if isinstance(f.dataType, StringType)]


def varlistn(df: DataFrame) -> list[str]:
    """Get numeric variable names. Replaces %varlistn."""
    numeric_types = (IntegerType, LongType, DoubleType, FloatType)
    return [f.name for f in df.schema.fields if isinstance(f.dataType, numeric_types)]


def vartype(df: DataFrame, var: str) -> str:
    """Get variable type ('C' or 'N'). Replaces %vartype."""
    field = df.schema[var]
    return "C" if isinstance(field.dataType, StringType) else "N"


def varlen(df: DataFrame, var: str) -> int:
    """Get variable length. Replaces %varlen."""
    field = df.schema[var]
    if isinstance(field.dataType, StringType):
        row = df.select(F.max(F.length(F.col(var)))).collect()[0]
        return row[0] or 0
    return 8  # numeric default in SAS


def varlabel(df: DataFrame, var: str) -> str:
    """Get variable label/comment from metadata. Replaces %varlabel."""
    field = df.schema[var]
    return field.metadata.get("comment", var)
