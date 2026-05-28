"""Unit tests for diff report generation."""
import pytest
from src.comparison.diff_report import generate_text_report, generate_lib_report
from src.comparison.compare_datasets import DatasetComparisonResult
from src.comparison.compare_vars import VarComparisonResult


class TestGenerateTextReport:
    def test_basic_report(self):
        var_result = VarComparisonResult(
            left_only=["extra_col"], right_only=[], common=["id", "name"]
        )
        result = DatasetComparisonResult(
            var_comparison=var_result,
            row_count_base=100,
            row_count_comp=100,
            rows_base_only=0,
            rows_comp_only=0,
            rows_matched=100,
            value_diffs=None,
            summary={"match_pct": 100.0, "total_diffs": 0, "total_comparisons": 200},
        )
        report = generate_text_report(result, title="Test Report")
        assert "Test Report" in report
        assert "100" in report
        assert "100.00%" in report
        assert "extra_col" in report

    def test_report_with_diffs(self):
        var_result = VarComparisonResult(
            left_only=[], right_only=["new_col"], common=["id", "val"]
        )
        result = DatasetComparisonResult(
            var_comparison=var_result,
            row_count_base=50,
            row_count_comp=60,
            rows_base_only=5,
            rows_comp_only=15,
            rows_matched=45,
            value_diffs=None,
            summary={"match_pct": 90.0, "total_diffs": 5, "total_comparisons": 90},
        )
        report = generate_text_report(result)
        assert "90.00%" in report
        assert "new_col" in report

    def test_report_no_extras(self):
        var_result = VarComparisonResult(left_only=[], right_only=[], common=["id"])
        result = DatasetComparisonResult(
            var_comparison=var_result,
            row_count_base=10,
            row_count_comp=10,
            rows_base_only=0,
            rows_comp_only=0,
            rows_matched=10,
            value_diffs=None,
            summary={"match_pct": 100.0, "total_diffs": 0, "total_comparisons": 10},
        )
        report = generate_text_report(result)
        lines = report.split("\n")
        extra_lines = [l for l in lines if l.startswith("Base-only variables:") or l.startswith("Comp-only variables:")]
        assert extra_lines == []


class TestGenerateLibReport:
    def test_multi_dataset_report(self):
        var_result = VarComparisonResult(left_only=[], right_only=[], common=["id"])
        r1 = DatasetComparisonResult(
            var_comparison=var_result,
            row_count_base=100,
            row_count_comp=100,
            rows_base_only=0,
            rows_comp_only=0,
            rows_matched=100,
            value_diffs=None,
            summary={"match_pct": 100.0, "total_diffs": 0},
        )
        r2 = DatasetComparisonResult(
            var_comparison=var_result,
            row_count_base=50,
            row_count_comp=50,
            rows_base_only=0,
            rows_comp_only=0,
            rows_matched=50,
            value_diffs=None,
            summary={"match_pct": 95.0, "total_diffs": 3},
        )
        report = generate_lib_report({"adsl": r1, "adtte": r2})
        assert "adsl" in report
        assert "adtte" in report
        assert "Library Comparison Report" in report
