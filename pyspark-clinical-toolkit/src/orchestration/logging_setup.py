"""Structured logging - replaces %scanlog post-hoc log scanning."""
import logging
import sys


def setup_logging(level: str = "INFO") -> None:
    """Configure structured logging for the pipeline."""
    root = logging.getLogger()
    root.setLevel(getattr(logging, level))

    if not root.handlers:
        root.addHandler(logging.StreamHandler(sys.stdout))
        root.addHandler(logging.FileHandler("/tmp/clinical_pipeline.log", mode="a"))

    for handler in root.handlers:
        handler.setFormatter(
            logging.Formatter("%(asctime)s | %(name)s | %(levelname)s | %(message)s")
        )

    logging.getLogger("py4j").setLevel(logging.WARNING)
    logging.getLogger("pyspark").setLevel(logging.WARNING)
