.PHONY: install test lint run clean

install:
	pip install -r requirements.txt

test:
	python -m pytest tests/ -v

lint:
	python -m py_compile app.py
	python -m py_compile tests/test_data_validation.py
	python -m py_compile tests/test_compare.py

run:
	python app.py

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
