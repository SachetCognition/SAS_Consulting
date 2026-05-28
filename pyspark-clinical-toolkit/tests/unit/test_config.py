"""Unit tests for configuration."""
import pytest
from src.orchestration.config import PipelineConfig


class TestPipelineConfig:
    def test_defaults(self):
        config = PipelineConfig()
        assert config.spark_master == "local[*]"
        assert config.spark_driver_memory == "4g"
        assert config.log_level == "INFO"

    def test_custom_values(self):
        config = PipelineConfig(
            source_adam_path="/custom/adam",
            spark_master="local[2]",
            log_level="DEBUG",
        )
        assert config.source_adam_path == "/custom/adam"
        assert config.spark_master == "local[2]"

    def test_from_yaml_default(self):
        config = PipelineConfig.from_yaml("nonexistent")
        assert config.spark_master == "local[*]"

    def test_from_yaml_dev(self):
        config = PipelineConfig.from_yaml("dev")
        assert config.spark_master == "local[*]"
        assert config.log_level == "INFO"
