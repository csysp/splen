"""Shared fixtures.

synthetic_dir     a made-up dataset in the layout of data/ (tests/synthetic.py), written once per test run.
                  It holds its own made-up NFCI vintage file (vintage/NFCI.csv), so the default rules
                  (Amendment 1: NFCI as published at the time) run on it without the real file
                  and made-up FactSet estimates (factset/estimates.csv, context only)
repo_on_synthetic points the repo's data-folder constants at it, for code that takes no folder argument
real_dir          the real data/ folder; tests that ask for it are skipped when data/SPY.csv is absent
"""
import os
import shutil
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import data as D
import strategy

import synthetic

REAL_DIR = os.path.join(REPO, "data")
# Saved frames of ref.build on the real data: ref_calm*_vx*.pkl (revised NFCI, the default until Amendment 1)
# and ref_pit_calm*_vx*.pkl (NFCI as published, the default since). See tests/test_real_data.py.
GOLDEN_DIR = os.environ.get("SPLEN_GOLDEN_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "golden"))


@pytest.fixture(scope="session")
def synthetic_dir(tmp_path_factory):
    folder = tmp_path_factory.mktemp("synthetic") / "data"
    synthetic.write_dataset(str(folder))
    return str(folder)


@pytest.fixture(scope="session")
def synthetic_frame(synthetic_dir):
    """strategy.build on the synthetic data with the current rules (point-in-time NFCI from the synthetic vintages)."""
    return strategy.build(strategy.Params(), synthetic_dir)


@pytest.fixture
def repo_on_synthetic(monkeypatch, synthetic_dir):
    """Make ref.build(), strategy.build() and the other no-argument loaders read the synthetic folder.

    The folder is a default argument in several places, so the defaults are patched as well as the constants."""
    import stress_overlay
    monkeypatch.setattr(strategy, "DATA_DIR", synthetic_dir)
    monkeypatch.setattr(D, "CACHE", synthetic_dir)
    monkeypatch.setattr(stress_overlay, "HERE", os.path.dirname(synthetic_dir))
    monkeypatch.setattr(strategy.fred_raw, "__defaults__", (None, synthetic_dir))
    monkeypatch.setattr(strategy.load_inputs, "__defaults__", (strategy.Params(), synthetic_dir))
    monkeypatch.setattr(strategy.build, "__defaults__", (strategy.Params(), synthetic_dir))
    monkeypatch.setattr(D.load_prices, "__defaults__", (synthetic_dir,))
    monkeypatch.setattr(D.load_fred, "__defaults__", (synthetic_dir,))
    return synthetic_dir


@pytest.fixture(scope="session")
def real_dir():
    if not os.path.exists(os.path.join(REAL_DIR, "SPY.csv")):
        pytest.skip("real data not present (data/SPY.csv)")
    return REAL_DIR


@pytest.fixture
def copy_of_synthetic(synthetic_dir, tmp_path):
    """A private copy of the synthetic folder that a test may damage."""
    folder = tmp_path / "data"
    shutil.copytree(synthetic_dir, folder)
    return str(folder)
