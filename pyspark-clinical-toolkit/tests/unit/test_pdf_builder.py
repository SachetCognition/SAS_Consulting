"""Unit tests for PDF builder."""
import pytest
from pathlib import Path
from src.reporting.pdf_builder import ClinicalPDFReport


class TestClinicalPDFReport:
    def test_create_report(self, tmp_path):
        report = ClinicalPDFReport(title="Test Report")
        report.add_text_section("Section 1", "This is test content.\nLine 2.")
        output = str(tmp_path / "test_report.pdf")
        result = report.save(output)
        assert Path(result).exists()
        assert Path(result).stat().st_size > 0

    def test_multiple_sections(self, tmp_path):
        report = ClinicalPDFReport(title="Multi-Section Report")
        report.add_text_section("Heading A", "Body A content here.")
        report.add_text_section("Heading B", "Body B content here.")
        output = str(tmp_path / "multi.pdf")
        result = report.save(output)
        assert Path(result).exists()

    def test_image_page_missing_file(self, tmp_path):
        report = ClinicalPDFReport(title="Image Report")
        report.add_image_page("/nonexistent/file.png", caption="Missing image")
        output = str(tmp_path / "img_report.pdf")
        result = report.save(output)
        assert Path(result).exists()

    def test_nested_output_dir(self, tmp_path):
        report = ClinicalPDFReport(title="Nested")
        report.add_text_section("Test", "Content")
        output = str(tmp_path / "subdir" / "nested" / "report.pdf")
        result = report.save(output)
        assert Path(result).exists()
