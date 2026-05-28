"""Schema registry for clinical dataset standards."""
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    IntegerType,
    DoubleType,
    DateType,
)

ADSL_SCHEMA = StructType([
    StructField("usubjid", StringType(), False),
    StructField("trt01p", StringType(), True),
    StructField("trt01pn", IntegerType(), True),
    StructField("age", IntegerType(), True),
    StructField("sex", StringType(), True),
    StructField("race", StringType(), True),
    StructField("randdt", DateType(), True),
    StructField("trtsdt", DateType(), True),
    StructField("trtedt", DateType(), True),
    StructField("saffl", StringType(), True),
    StructField("ittfl", StringType(), True),
])

ADLBC_SCHEMA = StructType([
    StructField("usubjid", StringType(), False),
    StructField("paramcd", StringType(), False),
    StructField("param", StringType(), True),
    StructField("avisit", StringType(), True),
    StructField("avisitn", IntegerType(), True),
    StructField("aval", DoubleType(), True),
    StructField("base", DoubleType(), True),
    StructField("chg", DoubleType(), True),
    StructField("anrlo", DoubleType(), True),
    StructField("anrhi", DoubleType(), True),
    StructField("trt01p", StringType(), True),
    StructField("saffl", StringType(), True),
])

ADTTE_SCHEMA = StructType([
    StructField("usubjid", StringType(), False),
    StructField("paramcd", StringType(), False),
    StructField("param", StringType(), True),
    StructField("startdt", DateType(), True),
    StructField("aval", DoubleType(), True),
    StructField("cnsr", IntegerType(), True),
    StructField("evntdesc", StringType(), True),
    StructField("trt01p", StringType(), True),
])

SCHEMAS = {
    "adsl": ADSL_SCHEMA,
    "adlbc": ADLBC_SCHEMA,
    "adtte": ADTTE_SCHEMA,
}


def get_schema(domain: str) -> StructType:
    """Get schema for a clinical domain."""
    key = domain.lower()
    if key not in SCHEMAS:
        raise KeyError(f"No schema registered for domain: {domain}")
    return SCHEMAS[key]
