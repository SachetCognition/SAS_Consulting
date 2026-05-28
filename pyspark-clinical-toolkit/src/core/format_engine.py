"""Format engine - replaces SAS format catalogs and PUT() function pattern."""
from pyspark.sql import DataFrame, functions as F
from typing import Any


class FormatCatalog:
    """Replaces SAS format catalogs (.sas7bcat files).

    In SAS: proc format; value trtfmt 1='Drug A' 2='Drug B' 3='Placebo'; run;
    Here:   catalog.add_format("trtfmt", {1: "Drug A", 2: "Drug B", 3: "Placebo"})
    """

    def __init__(self) -> None:
        self._formats: dict[str, dict] = {}

    def add_format(
        self, name: str, mappings: dict[Any, str], other: str | None = None
    ) -> None:
        """Register a format. 'other' is the SAS OTHER= keyword."""
        self._formats[name] = {"mappings": mappings, "other": other}

    def get_format(self, name: str) -> dict:
        """Retrieve format definition."""
        if name not in self._formats:
            raise KeyError(f"Format '{name}' not found in catalog")
        return self._formats[name]

    def list_formats(self) -> list[str]:
        """List all registered formats."""
        return list(self._formats.keys())

    def apply(
        self,
        df: DataFrame,
        col: str,
        format_name: str,
        output_col: str | None = None,
    ) -> DataFrame:
        """Apply format to column. Equivalent to PUT(col, format.) in SAS."""
        fmt = self._formats[format_name]
        target_col = output_col or col

        mapping_pairs: list = []
        for key, value in fmt["mappings"].items():
            mapping_pairs.extend([F.lit(key), F.lit(value)])

        mapping_expr = F.create_map(mapping_pairs)
        result = mapping_expr[F.col(col)]

        if fmt["other"] is not None:
            result = F.coalesce(result, F.lit(fmt["other"]))

        return df.withColumn(target_col, result)

    def reverse_format(self, name: str) -> dict[str, Any]:
        """Reverse a format (value->key). Replaces %revfmt."""
        fmt = self._formats[name]
        return {v: k for k, v in fmt["mappings"].items()}

    def apply_input(
        self,
        df: DataFrame,
        col: str,
        format_name: str,
        output_col: str | None = None,
    ) -> DataFrame:
        """Apply INPUT() equivalent - reverse lookup."""
        reversed_map = self.reverse_format(format_name)
        target_col = output_col or col
        mapping_pairs: list = []
        for key, value in reversed_map.items():
            mapping_pairs.extend([F.lit(key), F.lit(value)])
        mapping_expr = F.create_map(mapping_pairs)
        return df.withColumn(target_col, mapping_expr[F.col(col)])
