"""The expected-value engine: it agrees with the simulation where it should, moves the right way with each lever,
and the workbook and the tool are built from it."""
import json

import pytest

import config as C
import demand
import engine


@pytest.fixture(scope="module")
def setup():
    d = demand.plan(300)
    inp = engine.inputs(d)
    return d, inp, engine.run(inp)


def test_supply_and_demand_agree_with_the_simulation(setup):
    d, _, e = setup
    sim = d["years"].set_index("year")
    for r in e["years"]:
        assert r["supply"] == pytest.approx(sim.loc[r["year"], "supply"], rel=0.005)   # 300 simulations: noise
        assert r["demand"] == pytest.approx(sim.loc[r["year"], "demand"], rel=1e-9)


def test_expected_hires_are_fewer_than_simulated(setup):
    """The cost of uncertainty: hires at the average supply understate the average of the hires."""
    d, _, e = setup
    sim = d["years"].set_index("year")
    assert e["years"][0]["hires"] < sim.loc[C.YEARS[0], "hires"]


@pytest.mark.parametrize("lever, value, field, sign", [
    ("exit_x", 1.3, "hires", 1), ("exit_x", 1.3, "supply", -1), ("growth_x", 2.0, "demand", 1),
    ("automation", 0.0, "demand", 1), ("hire_months_x", 1.5, "contractor_cost", 1),
])
def test_levers_move_the_plan(setup, lever, value, field, sign):
    _, inp, e = setup
    moved = engine.run(inp, {lever: value})
    base = sum(r[field] for r in e["years"])
    new = sum(r[field] for r in moved["years"])
    assert (new - base) * sign > 0


def test_competing_risks():
    pe, pp = engine.competing(0.2, 0.1)
    assert pe + pp == pytest.approx(1 - 2.718281828459045 ** -0.3)
    assert engine.competing(0.0, 0.0) == (0.0, 0.0)


def test_published_inputs_and_vectors_match():
    web = json.loads((C.ROOT / "web" / "velatura" / "inputs.json").read_text(encoding="utf-8"))
    vec = json.loads((C.ROOT / "tests" / "fixtures" / "js_vectors.json").read_text(encoding="utf-8"))
    base = next(c for c in vec["cases"] if c["name"] == "Base")
    assert base["years"] == engine.run(web)["years"]
    assert len(web["cells"]) == len(C.COUNTRIES) * len(C.DEPARTMENTS) * len(C.LEVELS)


def test_workbook_has_its_sheets_and_checks():
    from openpyxl import load_workbook
    wb = load_workbook(C.ROOT / "deliverables" / "strategic_workforce_plan.xlsx")
    assert wb.sheetnames == ["Read me", "Summary", "Drivers", "Cells", "Supply", "Demand", "Hires", "Reconciliation"]
    rec = wb["Reconciliation"]
    assert rec.max_row - 6 > 700
    assert str(wb["Summary"]["D5"].value).startswith("=SUM(")
