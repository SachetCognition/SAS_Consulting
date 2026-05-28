"""Unit tests for boxplot engine."""
import pytest
from unittest.mock import patch, MagicMock
from pyspark.sql import functions as F
from src.reporting.boxplot_engine import ClinicalBoxPlot


class TestClinicalBoxPlot:
    def test_init(self, sample_adlbc):
        config = {"m_var": "aval", "t_var": "trt01p"}
        bp = ClinicalBoxPlot(sample_adlbc, config)
        assert bp.data is not None
        assert bp.config["m_var"] == "aval"

    @patch("src.reporting.boxplot_engine.go.Figure")
    def test_render_boxplot_empty_data(self, mock_fig, spark):
        df = spark.createDataFrame(
            [],
            "paramcd: string, param: string, aval: double, trt01p: string, avisit: string, atptn: int, atpt: string",
        )
        config = {"m_var": "aval", "t_var": "trt01p"}
        bp = ClinicalBoxPlot(df, config)

        mock_param = MagicMock()
        mock_param.paramcd = "ALB"
        mock_param.param = "Albumin"
        mock_tp = MagicMock()
        mock_tp.atptn = 1
        mock_tp.atpt = "TP 1"

        result = bp._render_boxplot(df, mock_param, mock_tp, "/tmp/test_plots")
        assert result is None

    def test_generate_all_empty(self, spark, tmp_path):
        df = spark.createDataFrame(
            [],
            "paramcd: string, param: string, aval: double, trt01p: string, avisit: string, atptn: int, atpt: string",
        )
        config = {"m_var": "aval", "t_var": "trt01p"}
        bp = ClinicalBoxPlot(df, config)
        files = bp.generate_all(str(tmp_path / "plots"))
        assert files == []

    @patch("src.reporting.boxplot_engine.go.Figure")
    def test_render_with_ref_lines(self, mock_fig_cls, spark, tmp_path):
        data = spark.createDataFrame(
            [
                ("ALB", "Albumin", 75.0, "Drug A", "Week 1", 1, "TP 1", 55.0, 120.0),
                ("ALB", "Albumin", 80.0, "Drug B", "Week 1", 1, "TP 1", 55.0, 120.0),
            ],
            ["paramcd", "param", "aval", "trt01p", "avisit", "atptn", "atpt", "anrlo", "anrhi"],
        )
        config = {"m_var": "aval", "t_var": "trt01p", "lo_var": "anrlo", "hi_var": "anrhi"}
        bp = ClinicalBoxPlot(data, config)

        mock_fig = MagicMock()
        mock_fig_cls.return_value = mock_fig

        mock_param = MagicMock()
        mock_param.paramcd = "ALB"
        mock_param.param = "Albumin"
        mock_tp = MagicMock()
        mock_tp.atptn = 1
        mock_tp.atpt = "TP 1"

        result = bp._render_boxplot(data, mock_param, mock_tp, str(tmp_path))
        assert result is not None
        mock_fig.add_hline.assert_called()
        mock_fig.write_image.assert_called_once()

    @patch("src.reporting.boxplot_engine.go.Figure")
    def test_generate_all_with_data(self, mock_fig_cls, spark, tmp_path):
        data = spark.createDataFrame(
            [
                ("ALB", "Albumin", 75.0, "Drug A", "Week 1", 1, "TP 1"),
                ("ALB", "Albumin", 80.0, "Drug B", "Week 1", 1, "TP 1"),
            ],
            ["paramcd", "param", "aval", "trt01p", "avisit", "atptn", "atpt"],
        )
        config = {"m_var": "aval", "t_var": "trt01p"}
        bp = ClinicalBoxPlot(data, config)

        mock_fig = MagicMock()
        mock_fig_cls.return_value = mock_fig

        files = bp.generate_all(str(tmp_path / "plots"))
        assert len(files) == 1
        mock_fig.write_image.assert_called()
