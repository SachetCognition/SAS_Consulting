import os
import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(REPO_ROOT, "data")
ADAM_DIR = os.path.join(DATA_DIR, "adam")
SDTM_DIR = os.path.join(DATA_DIR, "sdtm")
ADAM_MOD_DIR = os.path.join(ADAM_DIR, "mod_01")
PROGRAMS_DIR = os.path.join(REPO_ROOT, "programs")


@pytest.fixture
def adam_dir():
    return ADAM_DIR


@pytest.fixture
def sdtm_dir():
    return SDTM_DIR


@pytest.fixture
def adam_mod_dir():
    return ADAM_MOD_DIR


@pytest.fixture
def programs_dir():
    return PROGRAMS_DIR
