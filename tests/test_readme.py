"""The figures the README quotes are the ones the pipeline writes."""
import pandas as pd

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
    import json
    readme = (C.ROOT / "README.md").read_text(encoding="utf-8")
    from openpyxl import load_workbook
    rec = load_workbook(C.ROOT / "deliverables" / "strategic_workforce_plan.xlsx")["Reconciliation"]
    n_wb = sum(1 for r in range(7, rec.max_row + 1) if rec[f"B{r}"].value)
    vec = json.loads((C.ROOT / "tests" / "fixtures" / "js_vectors.json").read_text(encoding="utf-8"))
    n_js = sum(len(c["years"]) * (len(c["years"][0]) - 1) + sum(len(r) for s in ("supply", "demand", "hires")
                                                                for r in c[s]) for c in vec["cases"])
    assert f"Python on {n_wb:,} values" in readme
    assert f"Python on {n_js:,} values" in readme
