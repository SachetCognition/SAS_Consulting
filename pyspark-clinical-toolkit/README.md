# PySpark Clinical Toolkit

A PySpark-based equivalent of the SAS clinical trial utilities in this repository. Designed to run locally and pass rigorous performance tests.

## Overview

This toolkit replaces the following SAS components with PySpark equivalents:

| SAS Component | PySpark Module | Description |
|---|---|---|
| Roland utility macros (`%words`, `%quotelst`, `%commas`, etc.) | `src/core/string_utils.py` | String/list manipulation |
| `%nobs`, `%nvars`, `%dsall` | `src/core/dataset_utils.py` | Dataset metadata inspection |
| `%varlist`, `%vartype`, `%varlen` | `src/core/variable_utils.py` | Variable-level utilities |
| `%makehash`, `%findinhash` | `src/core/hash_lookup.py` | Hash/broadcast join lookups |
| `PROC FORMAT`, `PUT()`, `INPUT()` | `src/core/format_engine.py` | Format catalog engine |
| `PROC SORT`, `%supasort`, `%nodupkey` | `src/core/sort_utils.py` | Sort and deduplication |
| `%drive` (XPT/SAS ingestion) | `src/ingestion/xpt_reader.py` | XPT/SAS7BDAT file ingestion |
| `%compvars` | `src/comparison/compare_vars.py` | Variable comparison |
| `%complibs`, `PROC COMPARE` | `src/comparison/compare_datasets.py` | Full dataset comparison |
| `%boxplot_each_param_tp` | `src/reporting/boxplot_engine.py` | PhUSE-style clinical box plots |

## Quick Start

```bash
cd pyspark-clinical-toolkit

# Install with dev dependencies
make install

# Run unit tests
make test-unit

# Run all tests (unit + integration + performance)
make test-all

# Generate synthetic clinical data
make generate-synthetic-data
```

## Project Structure

```
pyspark-clinical-toolkit/
├── src/
│   ├── core/           # Core utilities (strings, datasets, variables, formats, sorts)
│   ├── ingestion/      # XPT/SAS data readers and schema registry
│   ├── comparison/     # Dataset and variable comparison framework
│   ├── reporting/      # Box plots and PDF report generation
│   └── orchestration/  # Configuration and logging
├── tests/
│   ├── unit/           # Unit tests (>90% coverage target)
│   ├── integration/    # End-to-end pipeline tests
│   └── performance/    # Load and benchmark tests
├── synthetic_data/     # Synthetic clinical data generator
├── configs/            # YAML configuration files
├── pyproject.toml      # Project metadata and dependencies
└── Makefile            # Build and test commands
```

## Testing

The test suite includes:

- **Unit tests**: Comprehensive coverage of all core modules
- **Integration tests**: End-to-end pipeline validation
- **Performance tests**: Benchmarking with synthetic data at scale

Coverage target: **90%** (enforced via `pytest-cov`).

```bash
# Unit tests only (fastest)
make test-unit

# Integration tests
make test-integration

# Performance benchmarks
make test-performance

# Full suite with coverage report
make test-all
```

## Synthetic Data Generator

Generate CDISC-standard synthetic datasets at various scales:

| Profile | Subjects | Visits | Parameters | ~ADLBC Rows |
|---|---|---|---|---|
| small | 1,000 | 10 | 20 | 200K |
| medium | 10,000 | 20 | 50 | 10M |
| large | 100,000 | 30 | 100 | 300M |
| enterprise | 1,000,000 | 40 | 200 | 8B |

## Configuration

Environment-specific YAML configs in `configs/`:

- `dev.yaml` - Local development settings
- `test.yaml` - Test environment settings

## Dependencies

- **PySpark** >= 3.5.0 - Distributed data processing
- **pyreadstat** >= 1.2.0 - XPT/SAS7BDAT file reading
- **plotly** >= 5.18.0 - Clinical box plot generation
- **fpdf2** >= 2.7.0 - PDF report building
- **pydantic** >= 2.0.0 - Configuration validation
- **pandas** >= 2.0.0 - Local data manipulation
