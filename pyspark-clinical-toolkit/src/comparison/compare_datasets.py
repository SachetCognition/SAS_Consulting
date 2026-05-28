"""Dataset comparison - replaces %complibs and PROC COMPARE."""
from pyspark.sql import DataFrame, functions as F
from pyspark.sql.types import NumericType
from dataclasses import dataclass, field
from typing import Optional
from pathlib import Path

from .compare_vars import compare_vars, VarComparisonResult


@dataclass
class DatasetComparisonResult:
    var_comparison: VarComparisonResult
    row_count_base: int
    row_count_comp: int
    rows_base_only: int
    rows_comp_only: int
    rows_matched: int
    value_diffs: Optional[DataFrame]
    summary: dict = field(default_factory=dict)


def compare_datasets(
    base: DataFrame,
    comp: DataFrame,
    by: list[str],
    tolerance: float = 1e-10,
) -> DatasetComparisonResult:
    """
    Full dataset comparison. Replaces:
      %compare(base=adam.adtte, comp=adam_mod.adtte, by=usubjid)
    and PROC COMPARE functionality.
    """
    var_result = compare_vars(base, comp)

    base_count = base.count()
    comp_count = comp.count()

    base_keys = base.select(by).distinct()
    comp_keys = comp.select(by).distinct()

    base_only_keys = base_keys.subtract(comp_keys)
    comp_only_keys = comp_keys.subtract(base_keys)
    common_keys = base_keys.intersect(comp_keys)

    rows_base_only = base_only_keys.count()
    rows_comp_only = comp_only_keys.count()
    rows_matched = common_keys.count()

    common_vars = [v for v in var_result.common if v not in by]

    if common_vars and rows_matched > 0:
        base_common = base.join(common_keys, on=by, how="inner").alias("b")
        comp_common = comp.join(common_keys, on=by, how="inner").alias("c")

        joined = base_common.join(comp_common, on=by, how="inner")

        diff_cols = []
        for col in common_vars:
            b_col = F.col(f"b.{col}")
            c_col = F.col(f"c.{col}")

            field_type = base.schema[col].dataType
            if isinstance(field_type, NumericType):
                diff_expr = F.when(F.abs(b_col - c_col) > tolerance, F.lit(col))
            else:
                diff_expr = F.when(b_col != c_col, F.lit(col))
            diff_cols.append(diff_expr)

        diff_array = F.array(*diff_cols)
        diff_filtered = F.array_except(
            diff_array, F.array(F.lit(None).cast("string"))
        )

        value_diffs = (
            joined.withColumn("_diff_vars", diff_filtered)
            .filter(F.size("_diff_vars") > 0)
            .select(by + ["_diff_vars"])
        )
    else:
        value_diffs = None

    diff_count = value_diffs.count() if value_diffs else 0
    match_pct = (
        ((rows_matched - diff_count) / rows_matched * 100) if rows_matched > 0 else 100.0
    )

    return DatasetComparisonResult(
        var_comparison=var_result,
        row_count_base=base_count,
        row_count_comp=comp_count,
        rows_base_only=rows_base_only,
        rows_comp_only=rows_comp_only,
        rows_matched=rows_matched,
        value_diffs=value_diffs,
        summary={
            "match_pct": match_pct,
            "total_diffs": diff_count,
            "total_comparisons": rows_matched * len(common_vars) if common_vars else 0,
        },
    )


def compare_libs(
    spark,
    base_path: str,
    comp_path: str,
    by: list[str] | None = None,
) -> dict[str, DatasetComparisonResult]:
    """Compare all datasets in two directories. Replaces %complibs(lib1, lib2)."""
    base_tables = {p.stem for p in Path(base_path).iterdir() if p.is_dir()}
    comp_tables = {p.stem for p in Path(comp_path).iterdir() if p.is_dir()}
    common_tables = base_tables & comp_tables

    results = {}
    for table in sorted(common_tables):
        base_df = spark.read.parquet(f"{base_path}/{table}")
        comp_df = spark.read.parquet(f"{comp_path}/{table}")
        sort_by = by or base_df.columns[:1]
        results[table] = compare_datasets(base_df, comp_df, by=sort_by)

    return results
