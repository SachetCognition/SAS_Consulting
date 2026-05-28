"""Python reimplementation of the SAS compare macros for testing.

Replicates the logic of compvars, complibs, and compare macros from
the SAS programs in programs/example_compare/.
"""

import os
import glob

import pandas as pd
import pyreadstat
import pytest

from tests.conftest import ADAM_DIR, ADAM_MOD_DIR


def read_sas(path):
    df, _ = pyreadstat.read_sas7bdat(path)
    return df


def sas_datasets(directory):
    return {
        os.path.splitext(os.path.basename(f))[0]: f
        for f in sorted(glob.glob(os.path.join(directory, "*.sas7bdat")))
    }


class TestCompVars:
    """Replicate %compvars macro: compare variable lists between datasets."""

    def test_adtte_variable_differences(self, adam_dir, adam_mod_dir):
        base = read_sas(os.path.join(adam_dir, "adtte.sas7bdat"))
        mod = read_sas(os.path.join(adam_mod_dir, "adtte.sas7bdat"))

        base_vars = set(base.columns)
        mod_vars = set(mod.columns)

        left_only = base_vars - mod_vars
        right_only = mod_vars - base_vars
        both = base_vars & mod_vars

        assert "SAFFL" in left_only, "SAFFL should be in base but not mod"
        assert "newvar" in right_only, "newvar should be in mod but not base"
        assert len(both) > 0, "Should have common variables"

    def test_adsl_same_variables(self, adam_dir, adam_mod_dir):
        base = read_sas(os.path.join(adam_dir, "adsl.sas7bdat"))
        mod = read_sas(os.path.join(adam_mod_dir, "adsl.sas7bdat"))

        assert set(base.columns) == set(mod.columns), "ADSL variables should match"


class TestCompLibs:
    """Replicate %complibs macro: compare identically-named datasets in two libraries."""

    def test_common_datasets_exist(self, adam_dir, adam_mod_dir):
        base_ds = set(sas_datasets(adam_dir).keys())
        mod_ds = set(sas_datasets(adam_mod_dir).keys())
        common = base_ds & mod_ds

        assert len(common) >= 3, f"Should have at least 3 common datasets, found: {common}"

    def test_mod_has_new_dataset(self, adam_dir, adam_mod_dir):
        base_ds = set(sas_datasets(adam_dir).keys())
        mod_ds = set(sas_datasets(adam_mod_dir).keys())
        mod_only = mod_ds - base_ds

        assert "new" in mod_only, "Modified library should contain 'new' dataset"


class TestCompare:
    """Replicate %compare macro: detailed dataset comparison by key variable."""

    def test_adtte_observation_differences(self, adam_dir, adam_mod_dir):
        base = read_sas(os.path.join(adam_dir, "adtte.sas7bdat"))
        mod = read_sas(os.path.join(adam_mod_dir, "adtte.sas7bdat"))

        assert len(base) != len(mod), "Modified ADTTE should have different row count"

    def test_adtte_value_differences(self, adam_dir, adam_mod_dir):
        base = read_sas(os.path.join(adam_dir, "adtte.sas7bdat"))
        mod = read_sas(os.path.join(adam_mod_dir, "adtte.sas7bdat"))

        common_cols = sorted(set(base.columns) & set(mod.columns))
        base_sorted = base[common_cols].sort_values("USUBJID").reset_index(drop=True)
        mod_sorted = mod[common_cols].sort_values("USUBJID").reset_index(drop=True)

        min_rows = min(len(base_sorted), len(mod_sorted))
        diffs = (base_sorted.head(min_rows) != mod_sorted.head(min_rows)).any().any()
        assert diffs, "Should detect value differences between base and mod ADTTE"

    def test_advs_identical_structure(self, adam_dir, adam_mod_dir):
        base = read_sas(os.path.join(adam_dir, "advs.sas7bdat"))
        mod = read_sas(os.path.join(adam_mod_dir, "advs.sas7bdat"))

        assert set(base.columns) == set(mod.columns), "ADVS structure should match"
