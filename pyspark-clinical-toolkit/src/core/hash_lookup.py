"""Hash/lookup join utilities - replaces SAS hash object pattern."""
from pyspark.sql import DataFrame, functions as F


def hash_join(
    main_df: DataFrame,
    lookup_df: DataFrame,
    key_vars: list[str],
    data_vars: list[str],
    how: str = "left",
) -> DataFrame:
    """
    Replaces SAS hash object pattern:
      declare hash h(dataset: "lookup");
      h.defineKey("key1", "key2");
      h.defineData("data1", "data2");
      h.defineDone();
      rc = h.find();

    Uses broadcast join for performance (equivalent to in-memory hash).
    """
    lookup_subset = lookup_df.select(key_vars + data_vars).dropDuplicates(key_vars)
    return main_df.join(F.broadcast(lookup_subset), on=key_vars, how=how)


def hash_lookup_with_default(
    main_df: DataFrame,
    lookup_df: DataFrame,
    key_vars: list[str],
    data_vars: list[str],
    defaults: dict | None = None,
) -> DataFrame:
    """Hash join with default values for non-matches (replaces rc=h.find() with if rc!=0 logic)."""
    result = hash_join(main_df, lookup_df, key_vars, data_vars, how="left")
    if defaults:
        for col_name, default_val in defaults.items():
            result = result.withColumn(
                col_name,
                F.coalesce(F.col(col_name), F.lit(default_val)),
            )
    return result
