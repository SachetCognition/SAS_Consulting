"""Variable comparison - replaces %compvars macro."""
from pyspark.sql import DataFrame
from dataclasses import dataclass


@dataclass
class VarComparisonResult:
    left_only: list[str]
    right_only: list[str]
    common: list[str]

    @property
    def summary(self) -> dict:
        return {
            "left_only_count": len(self.left_only),
            "right_only_count": len(self.right_only),
            "common_count": len(self.common),
        }


def compare_vars(df1: DataFrame, df2: DataFrame) -> VarComparisonResult:
    """
    Compare variable lists between two DataFrames.
    Replaces %compvars(ds1, ds2) which sets &_left_, &_right_, &_both_ macro vars.
    """
    cols1 = set(c.upper() for c in df1.columns)
    cols2 = set(c.upper() for c in df2.columns)

    cols1_map = {c.upper(): c for c in df1.columns}
    cols2_map = {c.upper(): c for c in df2.columns}

    left_only = sorted([cols1_map[c] for c in cols1 - cols2])
    right_only = sorted([cols2_map[c] for c in cols2 - cols1])
    common = sorted([cols1_map[c] for c in cols1 & cols2])

    return VarComparisonResult(left_only=left_only, right_only=right_only, common=common)
