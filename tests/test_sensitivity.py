"""What moves the plan: the exit-rate range comes from the backtest, each lever moves the plan the way it should, the
department split adds up to the company figure, and the report quotes the CSVs the pipeline writes."""
import math

import pandas as pd
import pytest

import config as C
import demand
import engine
import sensitivity


@pytest.fixture(scope="module")
def sv(bt):
    inp = engine.inputs(demand.plan(300))
    return inp, sensitivity.run(inp, bt)


def test_exit_swing_is_read_from_the_backtest(bt):
    m = bt["methods"]
    start = m["Nobody leaves"]["total_expected"]
    chosen = m["One rate, with tenure"]
    s = sensitivity.exit_swing(bt)
    assert s == pytest.approx((start - chosen["total_actual"]) / (start - chosen["total_expected"]))
    assert s > 1          # the second half lost more people than the first half's rate implied
    assert sensitivity.ranges(bt)["exit_x"] == (round(2 - s, 3), round(s, 3))


def test_levers_move_the_plan_the_right_way(sv):
    _, r = sv
    t = r["tornado"].set_index("lever")
    for lever in ("exit_x", "growth_x"):
        assert t.loc[lever, "hires_low"] < 0 < t.loc[lever, "hires_high"]
    assert t.loc["automation", "hires_low"] > 0 > t.loc["automation", "hires_high"]   # more automation, fewer hires
    for lever in ("hire_months_x", "premium"):                                        # price, not volume
        assert abs(t.loc[lever, "hires_low"]) < 1e-9 and abs(t.loc[lever, "hires_high"]) < 1e-9
        assert t.loc[lever, "cost_low"] < 0 < t.loc[lever, "cost_high"]
    assert list(r["tornado"]["swing"]) == sorted(r["tornado"]["swing"], reverse=True)


def test_contractor_premium_is_linear(sv):
    """Contractor cost is hires x months x cost x premium, so the cost moves in proportion to the premium."""
    inp, r = sv
    t = r["tornado"].set_index("lever")
    base = sum(y["contractor_cost"] for y in engine.run(inp)["years"])
    assert t.loc["premium", "cost_high"] == pytest.approx(base * (1.6 / C.CONTRACTOR_PREMIUM - 1))


def test_retention_cuts_hit_their_target_and_save_more_as_they_grow(sv):
    inp, r = sv
    ret = r["retention"]
    for _, row in ret.iterrows():
        h = inp["base_exit"] * row["exit_x"]
        assert 1 - math.exp(-h) == pytest.approx(row["exit_to"], abs=1e-9)
    assert ret["hires_saved"].is_monotonic_increasing and (ret["hires_saved"] > 0).all()
    assert ret["transition_saved"].is_monotonic_increasing


def test_department_split_adds_up_to_the_company(sv):
    _, r = sv
    dep, first = r["by_department"], r["retention"].iloc[0]
    assert set(dep["department"]) == set(C.DEPARTMENTS)
    assert dep["hires_saved"].sum() == pytest.approx(first["hires_saved"], rel=1e-9)
    assert dep["transition_saved"].sum() == pytest.approx(first["transition_saved"], rel=1e-9)
    assert dep["surplus_added"].sum() == pytest.approx(first["surplus_change"], rel=1e-9)


def test_report_quotes_the_pipeline():
    md = (C.REPORTS / "plan.md").read_text(encoding="utf-8")
    t = pd.read_csv(C.REPORTS / "sensitivity.csv")
    ret = pd.read_csv(C.REPORTS / "retention_value.csv")
    dep = pd.read_csv(C.REPORTS / "retention_by_department.csv").set_index("department")
    assert "## 6. What moves the plan" in md
    assert md.index("| " + t.iloc[0]["assumption"]) < md.index("| " + t.iloc[-1]["assumption"])
    assert f"saves about {round(ret.iloc[0]['hires_saved']):,} hires" in md
    best = dep["net"].idxmax()
    assert f"in {best} a point is worth a net €{dep.loc[best, 'net'] / 1e6:.1f}M" in md
