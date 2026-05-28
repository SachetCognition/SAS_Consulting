"""Diff report generation for dataset comparisons."""
import logging
from .compare_datasets import DatasetComparisonResult

logger = logging.getLogger(__name__)


def generate_text_report(result: DatasetComparisonResult, title: str = "Dataset Comparison") -> str:
    """Generate a text summary of comparison results."""
    lines = [
        f"{'=' * 60}",
        f"  {title}",
        f"{'=' * 60}",
        "",
        "Variable Comparison:",
        f"  Common variables:    {result.var_comparison.summary['common_count']}",
        f"  Base-only variables: {result.var_comparison.summary['left_only_count']}",
        f"  Comp-only variables: {result.var_comparison.summary['right_only_count']}",
        "",
        "Row Comparison:",
        f"  Base row count: {result.row_count_base:,}",
        f"  Comp row count: {result.row_count_comp:,}",
        f"  Rows in base only: {result.rows_base_only:,}",
        f"  Rows in comp only: {result.rows_comp_only:,}",
        f"  Rows matched by key: {result.rows_matched:,}",
        "",
        "Value Comparison:",
        f"  Match percentage: {result.summary.get('match_pct', 0):.2f}%",
        f"  Total differences: {result.summary.get('total_diffs', 0):,}",
        f"{'=' * 60}",
    ]

    if result.var_comparison.left_only:
        lines.append(f"\nBase-only variables: {', '.join(result.var_comparison.left_only)}")
    if result.var_comparison.right_only:
        lines.append(f"Comp-only variables: {', '.join(result.var_comparison.right_only)}")

    return "\n".join(lines)


def generate_lib_report(results: dict[str, DatasetComparisonResult]) -> str:
    """Generate a summary report across multiple datasets."""
    lines = [
        f"{'=' * 70}",
        "  Library Comparison Report",
        f"{'=' * 70}",
        "",
        f"{'Dataset':<20} {'Base Rows':>12} {'Comp Rows':>12} {'Match %':>10} {'Diffs':>10}",
        f"{'-' * 70}",
    ]

    for name, result in sorted(results.items()):
        lines.append(
            f"{name:<20} {result.row_count_base:>12,} {result.row_count_comp:>12,} "
            f"{result.summary.get('match_pct', 0):>9.2f}% {result.summary.get('total_diffs', 0):>10,}"
        )

    lines.append(f"{'=' * 70}")
    return "\n".join(lines)
