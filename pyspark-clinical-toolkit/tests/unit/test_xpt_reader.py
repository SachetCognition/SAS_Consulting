"""Unit tests for XPT reader."""
import pytest
from pathlib import Path
from src.ingestion.xpt_reader import XPTIngestionPipeline


class TestXPTIngestionPipeline:
    def test_init_creates_target_dir(self, spark, tmp_path):
        target = str(tmp_path / "output")
        pipeline = XPTIngestionPipeline(spark, target)
        assert Path(target).exists()

    def test_ingest_missing_dir_raises(self, spark, tmp_path):
        pipeline = XPTIngestionPipeline(spark, str(tmp_path / "output"))
        with pytest.raises(FileNotFoundError):
            pipeline.ingest_directory("/nonexistent/path")

    def test_ingest_empty_dir(self, spark, tmp_path):
        source = tmp_path / "source"
        source.mkdir()
        pipeline = XPTIngestionPipeline(spark, str(tmp_path / "output"))
        result = pipeline.ingest_directory(str(source))
        assert result == {}
