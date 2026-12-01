import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import supply  # noqa: E402


@pytest.fixture(scope="session")
def bt():
    return supply.backtest(400)


@pytest.fixture(scope="session")
def pj():
    return supply.project(400)
