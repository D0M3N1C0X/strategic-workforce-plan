"""The figures the README quotes are the ones the pipeline writes."""
import json
import shutil
import subprocess

import pandas as pd
import pytest

import config as C

OWN = "Each cell's own rate"


def test_readme_figures():
    readme = (C.ROOT / "README.md").read_text(encoding="utf-8")
    s = pd.read_csv(C.REPORTS / "supply.csv")
    t = s[s["country"] == "All"].set_index("year").loc[C.YEARS[-1]]
    y = pd.read_csv(C.REPORTS / "plan_by_year.csv").set_index("year")
    b = pd.read_csv(C.REPORTS / "backtest.csv").set_index("rule")
    n = lambda x: f"{round(x):,}"
    expected = [f"about {n(t['supply'])} will still be here in June 2029",
                f"(80% range {n(t['low'])} to {n(t['high'])})",
                f"About {n(y['hires'].sum())} hires in three years", f"{n(y.loc['FY2027', 'hires'])} in FY2027",
                f"(80% range {n(y.loc['FY2027', 'hires_low'])} to {n(y.loc['FY2027', 'hires_high'])})",
                f"€{(y['hiring_cost'] + y['contractor_cost']).sum() / 1e6:.1f}M",
                f"misses by {b.loc['One rate, with tenure', 'wape'] * 100:.1f}%",
                f"rate by {b.loc[OWN, 'wape'] * 100:.1f}%"]
    assert [e for e in expected if e not in readme] == []


def test_readme_engine_counts():
    readme = (C.ROOT / "README.md").read_text(encoding="utf-8")
    from openpyxl import load_workbook
    rec = load_workbook(C.ROOT / "deliverables" / "strategic_workforce_plan.xlsx")["Reconciliation"]
    n_wb = sum(1 for r in range(7, rec.max_row + 1) if rec[f"B{r}"].value)
    vec = json.loads((C.ROOT / "tests" / "fixtures" / "js_vectors.json").read_text(encoding="utf-8"))
    n_js = sum(len(c["years"]) * (len(c["years"][0]) - 1) + sum(len(r) for s in ("supply", "demand", "hires")
                                                                for r in c[s]) for c in vec["cases"])
    assert f"Python on {n_wb:,} values" in readme
    assert f"Python on {n_js:,} values" in readme


def test_playbook_figures():
    """The playbook quotes the plan; these are the figures that move when the data does."""
    pb = (C.ROOT / "docs" / "playbook.md").read_text(encoding="utf-8")
    s = pd.read_csv(C.REPORTS / "supply.csv")
    t = s[s["country"] == "All"].set_index("year").loc[C.YEARS[-1]]
    y = pd.read_csv(C.REPORTS / "plan_by_year.csv").set_index("year")
    dep = pd.read_csv(C.REPORTS / "retention_by_department.csv").set_index("department")
    mv = pd.read_csv(C.REPORTS / "moves_by_threshold.csv").set_index("threshold")
    n = lambda x: f"{round(x):,}"
    best = dep["net"].idxmax()
    expected = [f"{n(t['supply'])} of 3,443 still here in June 2029 (80% range {n(t['low'])}-{n(t['high'])})",
                f"About {n(y['hires'].sum())} in three years, {n(y.loc['FY2027', 'hires'])} in FY2027 "
                f"(80% range {n(y.loc['FY2027', 'hires_low'])}-{n(y.loc['FY2027', 'hires_high'])})",
                f"a point of attrition in {best} is worth a net €{dep.loc[best, 'net'] / 1e6:.1f}M",
                (f"about {n(mv.loc[0.1, 'people'])} moves in three years at a 10% skills overlap"
                 if round(mv.loc[0.1, "people"]) else "no moves at a 10% skills overlap")
                + f", about {n(mv.loc[0.05, 'people'])} at 5%"]
    assert [e for e in expected if e not in pb] == []


def test_readme_retention_figures():
    readme = (C.ROOT / "README.md").read_text(encoding="utf-8")
    r = pd.read_csv(C.REPORTS / "retention_value.csv").iloc[0]
    dep = pd.read_csv(C.REPORTS / "retention_by_department.csv").set_index("department")
    best = dep["net"].idxmax()
    expected = [f"saves about {round(r['hires_saved']):,} hires and €{r['transition_saved'] / 1e6:.1f}M",
                f"{r['surplus_change'] / r['transition_saved']:.0%} of that returns",
                f"worth €{dep.loc[best, 'net'] / 1e6:.1f}M in {best}"]
    assert [e for e in expected if e not in readme] == []


def test_readme_esco_figures():
    readme = " ".join((C.ROOT / "README.md").read_text(encoding="utf-8").split())
    t = pd.read_csv(C.REPORTS / "job_titles_esco.csv")
    r = pd.read_csv(C.REPORTS / "reskilling.csv").set_index(["from", "to", "band"])
    cs = r.loc[("Customer Service", "Sales", "junior")]
    p = pd.read_csv(C.REPORTS / "talent_pools.csv")
    top = p[(p["country"] == "DE") & (p["department"] == "Customer Service")].iloc[0]
    named = t[t["status"] == "named"]
    same = int((named["agreement"] == "same").sum())
    expected = [f"{len(t)} local titles",
                f"for {len(named)} of the {len(t)}, and for {same} it is the one chosen by hand",
                f"lacks {cs['to_train']} of a sales account manager's {cs['essential']}",
                f"*{top['occupation']}* ({top['english']}) shares {top['similarity']:.0%}"]
    assert [e for e in expected if e not in readme] == []


def test_quoted_figures_of_the_company_tool():
    vec = json.loads((C.ROOT / "tests" / "fixtures" / "plan_vectors.json").read_text(encoding="utf-8"))
    years = next(c for c in vec["cases"] if c["name"] == "sample")["years"]
    here, hires = f"{years[-1]['here']:,.0f}", f"{sum(y['hires'] for y in years):,.0f}"
    readme = (C.ROOT / "README.md").read_text(encoding="utf-8")
    method = (C.ROOT / "docs" / "methodology.md").read_text(encoding="utf-8")
    assert f"{here} people still here" in readme and f"finds {here} of" in method and f"the tool's {hires}" in method
    assert f"in {len(vec['cases'])} plans" in readme


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node")
def test_readme_counts_the_tools_values():
    said = subprocess.run(["node", C.ROOT / "tests" / "js" / "check_plan.mjs"], capture_output=True, text=True,
                          check=True).stdout
    assert f"on {int(said.split()[0]):,} values in" in (C.ROOT / "README.md").read_text(encoding="utf-8")
