"""Unit tests for logging setup."""
import pytest
import logging
from src.orchestration.logging_setup import setup_logging


class TestSetupLogging:
    def test_info_level(self):
        setup_logging("INFO")
        root = logging.getLogger()
        assert root.level == logging.INFO

    def test_debug_level(self):
        setup_logging("DEBUG")
        root = logging.getLogger()
        assert root.level == logging.DEBUG

    def test_spark_loggers_suppressed(self):
        setup_logging("INFO")
        assert logging.getLogger("py4j").level == logging.WARNING
        assert logging.getLogger("pyspark").level == logging.WARNING
