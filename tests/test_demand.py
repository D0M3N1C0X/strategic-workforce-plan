"""Demand and the gap: FY2027 is workforce-cost-model's plan, costs are its rules, the hires solve the gap."""
import numpy as np
import pandas as pd
import pytest

import config as C
import demand
import wcm


@pytest.fixture(scope="module")
def d():
    return demand.plan(300)


def test_wcm_copies_are_pinned(tmp_path, monkeypatch):
    wcm._verify()
    path = next(iter(C.WCM_FILES))
    bad = tmp_path / "c.txt"
    bad.write_text(path.read_text(encoding="utf-8").replace("13.5", "14"), encoding="utf-8")
    monkeypatch.setattr(C, "WCM_FILES", {bad: C.WCM_FILES[path]})
    with pytest.raises(SystemExit):
        wcm._verify()


def test_fy2027_demand_is_the_cost_models_plan(d):
    today = d["supply"]["today_cells"].groupby(level=1).sum()
    fy27 = d["demand"][C.YEARS[0]].groupby(level="department").sum()
    for dep in C.DEPARTMENTS:
        assert fy27[dep] == pytest.approx(today[dep] * (1 + wcm.CONFIG.PLAN_TARGET[dep]))


def test_hr_keeps_its_ratio(d):
    dem = d["demand"]
    hr = dem.index.get_level_values("department") == C.RATIO_DEPARTMENT
    ratio = dem.loc[hr, C.YEARS[1]].sum() / dem.loc[~hr, C.YEARS[1]].sum()
    today = d["supply"]["today_cells"]
    t_hr = today.index.get_level_values(1) == C.RATIO_DEPARTMENT
    assert ratio == pytest.approx(today[t_hr].sum() / today[~t_hr].sum())


def test_automation_cuts_first_line_demand(d):
    dem = d["demand"]
    cs = dem.xs("Customer Service", level="department")
    first = cs[cs.index.get_level_values("level").isin(C.AUTOMATION["levels"])].sum()
    assert first[C.YEARS[2]] < first[C.YEARS[1]]


def test_hires_solve_the_gap():
    """With hires as solved, supply plus surviving hires is at least demand in every cell and year."""
    dem = pd.DataFrame({"FY2027": [10.0, 5.0], "FY2028": [12.0, 4.0], "FY2029": [12.0, 3.0]})
    sup = pd.DataFrame({"FY2027": [8.0, 6.0], "FY2028": [7.0, 5.0], "FY2029": [6.0, 4.0]})
    surv = np.array([0.8, 0.7, 0.6])
    h = demand.hires(dem, sup, surv)
    for k, y in enumerate(C.YEARS):
        head = sup[y] + sum(h[C.YEARS[j]] * surv[k - j] for j in range(k + 1))
        assert (head >= dem[y] - 1e-9).all()
    assert (h.iloc[1] == 0).all()                    # supply covers the second cell: no hires


def test_survival_falls(d):
    s = d["survival"]
    assert 1 > s[0] > s[1] > s[2] > 0


def test_cost_is_the_cost_models(d):
    """An Italian L3 at €30,000 costs the same here as in workforce-cost-model."""
    assert wcm.loaded("IT", 30000, "L3") == pytest.approx(
        wcm.COST.total("IT", 30000 * (1 + wcm.CONFIG.BONUS_TARGET["L3"]), 30000))
    assert (d["cost_per_head"] > 0).all()


def test_range_contains_the_central_figure(d):
    y = d["years"]
    assert ((y["hires_low"] <= y["hires"]) & (y["hires"] <= y["hires_high"])).all()
