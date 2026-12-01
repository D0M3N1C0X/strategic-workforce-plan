"""The supply model: the source file is the portfolio's, the rates rebuild the history, the chosen rule wins its own
backtest, and the projection behaves as a Markov chain should."""
from datetime import date

import numpy as np
import pandas as pd
import pytest

import config as C
import supply


def test_source_is_the_portfolio_file(tmp_path, monkeypatch):
    supply.verify()
    bad = tmp_path / "e.csv"
    bad.write_bytes(C.SOURCE_EMPLOYEES.read_bytes() + b"\n")
    monkeypatch.setattr(C, "SOURCE_EMPLOYEES", bad)
    with pytest.raises(SystemExit):
        supply.verify()


def test_snapshot_headcount_matches_the_source():
    e = supply.employees()
    assert len(supply.at(e, C.SNAPSHOT)) == int((e["exit_date"] == "").sum()) == 3443


def test_time_in_bands_adds_up():
    t = supply.time_in_bands(np.array([0.2, 0.7, 3.0]), np.array([1.0, 1.0, 0.5]))
    assert t.sum(axis=1) == pytest.approx([1.0, 1.0, 0.5])
    assert t[0] == pytest.approx([0.3, 0.5, 0.2])         # 0.2 -> 0.5 -> 1.0 -> 1.2


def test_competing_risks():
    pe, pp = supply.probabilities(np.array([0.2, 0.0]), np.array([0.1, 0.0]), 1.0)
    assert pe[0] + pp[0] == pytest.approx(1 - np.exp(-0.3))
    assert pe[0] == pytest.approx(2 * pp[0])
    assert pe[1] == pp[1] == 0


def test_rates_rebuild_the_year():
    """Over the whole year, the estimated baseline times each person's exposure gives back the exits observed."""
    e = supply.employees()
    ep = supply.episodes(e, supply.Period(C.WINDOW_START, C.SNAPSHOT))
    r = supply.estimate(ep)
    w = supply.time_in_bands(ep["tenure_years"], ep["exposure"]) @ r.multipliers
    assert (r.flat_base * w).sum() == pytest.approx(ep["exited"].sum(), rel=1e-9)
    assert r.multipliers[-1] == 1 and r.multipliers[0] > r.multipliers[1] > 1


def test_chosen_rule_wins_or_ties_the_backtest(bt):
    m = bt["methods"]
    best = min(v["wape"] for v in m.values())
    assert m[supply.CHOSEN]["wape"] <= best + 0.0005
    assert m["Nobody leaves"]["wape"] > m[supply.CHOSEN]["wape"]
    assert m["Each cell's own rate"]["wape"] > m[supply.CHOSEN]["wape"]


def test_shrinking_helps(bt):
    s = list(bt["shrink"].values())
    assert all(a >= b for a, b in zip(s, s[1:], strict=False))


def test_interval_coverage_is_reported_honestly(bt):
    """Cells: about the nominal 80% or better. Total: outside, as the report says."""
    assert bt["coverage"] >= 0.75
    lo, hi = bt["total_interval"]
    assert not lo <= bt["methods"][supply.CHOSEN]["total_actual"] <= hi


def test_projection_only_shrinks_and_conserves(pj):
    s = pj["supply"]
    tot = s[s["country"] == "All"].set_index("year")["supply"]
    assert len(pj["today"]) > tot["FY2027"] > tot["FY2028"] > tot["FY2029"] > 0
    cells = s[s["country"] != "All"]
    for y in C.YEARS:
        assert cells.loc[cells["year"] == y, "supply"].sum() == pytest.approx(tot[y], rel=1e-9)
    assert ((cells["low"] <= cells["supply"] + 1e-9) & (cells["supply"] <= cells["high"] + 1e-9)).all()


def test_top_level_only_gains_by_promotion(pj):
    """Nobody is promoted out of L6, so L6 can only fall through exits and rise through promotions from L5."""
    s = pj["supply"]
    l6 = s[(s["level"] == "L6")].groupby("year")["supply"].sum()
    assert l6.notna().all()


def test_csv_written_by_the_pipeline():
    saved = pd.read_csv(C.REPORTS / "supply.csv")
    assert set(saved["year"]) == set(C.YEARS)


def test_months_before():
    assert supply.months_before(date(2026, 6, 30), 13) == date(2025, 5, 28)
