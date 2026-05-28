.PHONY: install test test-unit test-integration test-performance test-all lint clean

install:
	pip install -e ".[dev]"

test-unit:
	pytest tests/unit/ -v --cov=src --cov-report=term-missing -n auto

test-integration:
	pytest tests/integration/ -v --cov=src --cov-report=term-missing

test-performance:
	pytest tests/performance/ -v -m performance --benchmark-enable

test-all:
	pytest tests/ -v --cov=src --cov-report=term-missing --cov-report=html --cov-fail-under=90

generate-synthetic-data:
	python -m synthetic_data.generator --profile large --output /tmp/clinical_load_test

clean:
	rm -rf .pytest_cache htmlcov .coverage /tmp/clinical_load_test /tmp/pyspark_toolkit_*
