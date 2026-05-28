"""Validate that all SAS7BDAT data files can be read and contain expected structure."""

import os
import glob

import pandas as pd
import pyreadstat
import pytest

from tests.conftest import ADAM_DIR, SDTM_DIR, ADAM_MOD_DIR


def _sas_files(directory):
    return sorted(glob.glob(os.path.join(directory, "*.sas7bdat")))


class TestADAMDatasets:
    """Validate ADaM datasets are readable and have expected key variables."""

    EXPECTED_DATASETS = ["adsl", "adae", "advs", "adtte"]

    def test_adam_directory_exists(self, adam_dir):
        assert os.path.isdir(adam_dir), f"ADaM directory not found: {adam_dir}"

    def test_expected_datasets_present(self, adam_dir):
        files = {os.path.splitext(os.path.basename(f))[0] for f in _sas_files(adam_dir)}
        for ds in self.EXPECTED_DATASETS:
            assert ds in files, f"Expected ADaM dataset missing: {ds}"

    @pytest.mark.parametrize("filename", _sas_files(ADAM_DIR))
    def test_adam_file_readable(self, filename):
        df, meta = pyreadstat.read_sas7bdat(filename)
        assert len(df) > 0, f"{filename} has no observations"
        assert len(df.columns) > 0, f"{filename} has no variables"

    def test_adsl_has_key_variables(self, adam_dir):
        df, _ = pyreadstat.read_sas7bdat(os.path.join(adam_dir, "adsl.sas7bdat"))
        required = {"STUDYID", "USUBJID", "AGE", "SEX", "RACE"}
        actual = set(df.columns)
        missing = required - actual
        assert not missing, f"ADSL missing key variables: {missing}"

    def test_adae_has_key_variables(self, adam_dir):
        df, _ = pyreadstat.read_sas7bdat(os.path.join(adam_dir, "adae.sas7bdat"))
        required = {"STUDYID", "USUBJID", "AEDECOD"}
        actual = set(df.columns)
        missing = required - actual
        assert not missing, f"ADAE missing key variables: {missing}"

    def test_adtte_has_key_variables(self, adam_dir):
        df, _ = pyreadstat.read_sas7bdat(os.path.join(adam_dir, "adtte.sas7bdat"))
        required = {"STUDYID", "USUBJID", "PARAMCD", "AVAL", "CNSR"}
        actual = set(df.columns)
        missing = required - actual
        assert not missing, f"ADTTE missing key variables: {missing}"

    def test_advs_has_key_variables(self, adam_dir):
        df, _ = pyreadstat.read_sas7bdat(os.path.join(adam_dir, "advs.sas7bdat"))
        required = {"STUDYID", "USUBJID", "PARAMCD", "AVAL"}
        actual = set(df.columns)
        missing = required - actual
        assert not missing, f"ADVS missing key variables: {missing}"


class TestSDTMDatasets:
    """Validate SDTM datasets are readable and have expected key variables."""

    EXPECTED_DATASETS = ["dm", "ae", "vs", "ex", "cm"]

    def test_sdtm_directory_exists(self, sdtm_dir):
        assert os.path.isdir(sdtm_dir), f"SDTM directory not found: {sdtm_dir}"

    def test_expected_datasets_present(self, sdtm_dir):
        files = {os.path.splitext(os.path.basename(f))[0] for f in _sas_files(sdtm_dir)}
        for ds in self.EXPECTED_DATASETS:
            assert ds in files, f"Expected SDTM dataset missing: {ds}"

    @pytest.mark.parametrize("filename", _sas_files(SDTM_DIR))
    def test_sdtm_file_readable(self, filename):
        try:
            df, meta = pyreadstat.read_sas7bdat(filename)
        except UnicodeDecodeError:
            df, meta = pyreadstat.read_sas7bdat(filename, encoding="latin1")
        assert len(df) > 0, f"{filename} has no observations"
        assert len(df.columns) > 0, f"{filename} has no variables"

    def test_dm_has_key_variables(self, sdtm_dir):
        df, _ = pyreadstat.read_sas7bdat(os.path.join(sdtm_dir, "dm.sas7bdat"))
        required = {"STUDYID", "USUBJID", "AGE", "SEX", "RACE"}
        actual = set(df.columns)
        missing = required - actual
        assert not missing, f"DM missing key variables: {missing}"


class TestModifiedDatasets:
    """Validate the modified ADaM datasets used for comparison testing."""

    def test_mod_directory_exists(self, adam_mod_dir):
        assert os.path.isdir(adam_mod_dir), f"Modified ADaM directory not found: {adam_mod_dir}"

    @pytest.mark.parametrize("filename", _sas_files(ADAM_MOD_DIR))
    def test_mod_file_readable(self, filename):
        df, meta = pyreadstat.read_sas7bdat(filename)
        assert len(df.columns) > 0, f"{filename} has no variables"
