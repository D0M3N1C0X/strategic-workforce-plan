"""
What moves the plan: each assumption pushed to a plausible low and high, one at a time, through the expected-value
engine (src/engine.py), and the value of keeping people.

A planning meeting asks two questions the base case cannot answer:

- **Which assumption matters most?** The plan rests on five settings: the exit rate, demand growth after FY2027,
  automation in Customer Service's first line, time to hire and the contractor premium. Each is moved alone, the
  others held at the base, and the change in three-year hires and in the cost of closing the gap (recruiting plus
  contractor cover while posts are vacant) is read off. Sorted by size, that is the order in which to check them.
- **What is a point of attrition worth?** The exit rate is the one lever HR can move. Cutting the yearly exit
  probability by one percentage point, from the rate the backtest chose, saves hires and money that a retention
  programme can be priced against.

The exit rate's range is not a guess: the backtest saw the rate move within the year it was tested on. Rates from
July-December 2025 implied a number of exits in January-June 2026; the actual number was higher by a ratio the
module reads from the backtest itself and uses as the plausible swing either way. The other ranges are illustrative
settings, stated next to the table, that a client would replace with its own.

The engine follows expected numbers, so its hires are a little lower than the simulation's (section 5 of the report:
the cost of uncertainty). The changes it shows are what this module is for; the base it starts from is the engine's.
"""
import math

import pandas as pd

import config as C
import engine
import supply

ILLUSTRATIVE = {
    "growth_x": (0.0, 2.0),                                  # no volume growth after FY2027, or twice the drivers
    "automation": (0.0, 2 * C.AUTOMATION["rate"]),           # none, or twice the base cut
    "hire_months_x": (0.7, 1.5),
    "premium": (1.2, 1.6),
}
LABELS = {
    "exit_x": "Exit rate",
    "growth_x": "Demand growth after FY2027",
    "automation": "Automation in Customer Service's first line",
    "hire_months_x": "Time to hire",
    "premium": "Contractor premium",
}
POINTS = (0.01, 0.02, 0.03)                                 # cuts in the yearly exit probability


def exit_swing(b: dict) -> float:
    """How much higher January-June's exits were than the first half's rate implied: actual over expected exits."""
    m = b["methods"]
    start = m["Nobody leaves"]["total_expected"]
    expected = start - m[supply.CHOSEN]["total_expected"]
    actual = start - m[supply.CHOSEN]["total_actual"]
    return actual / expected


def totals(inp: dict, levers: dict | None = None) -> dict:
    yrs = engine.run(inp, levers)["years"]
    return {"hires": sum(y["hires"] for y in yrs),
            "transition": sum(y["hiring_cost"] + y["contractor_cost"] for y in yrs),
            "surplus_cost": sum(y["surplus_cost"] for y in yrs),
            "people_2029": yrs[-1]["people_cost"]}


def ranges(b: dict) -> dict:
    s = exit_swing(b)
    return {"exit_x": (round(2 - s, 3), round(s, 3)), **ILLUSTRATIVE}


def tornado(inp: dict, b: dict) -> pd.DataFrame:
    base = totals(inp)
    rows = []
    for lever, (lo, hi) in ranges(b).items():
        a, z = totals(inp, {lever: lo}), totals(inp, {lever: hi})
        rows.append({"lever": lever, "assumption": LABELS[lever], "base": engine.LEVERS[lever], "low": lo, "high": hi,
                     "hires_low": a["hires"] - base["hires"], "hires_high": z["hires"] - base["hires"],
                     "cost_low": a["transition"] - base["transition"],
                     "cost_high": z["transition"] - base["transition"]})
    t = pd.DataFrame(rows)
    t["swing"] = (t["cost_high"] - t["cost_low"]).abs()
    t["base_hires"], t["base_cost"] = base["hires"], base["transition"]
    return t.sort_values("swing", ascending=False, kind="stable").reset_index(drop=True)


def retention(inp: dict) -> pd.DataFrame:
    """Hires and cost saved over three years if the yearly exit probability were lower by each of POINTS."""
    h = inp["base_exit"]
    p = 1 - math.exp(-h)
    base = totals(inp)
    rows = []
    for d in POINTS:
        x = -math.log(1 - (p - d)) / h
        t = totals(inp, {"exit_x": x})
        rows.append({"cut": d, "exit_from": p, "exit_to": p - d, "exit_x": x,
                     "hires_saved": base["hires"] - t["hires"],
                     "transition_saved": base["transition"] - t["transition"],
                     "surplus_change": t["surplus_cost"] - base["surplus_cost"]})
    return pd.DataFrame(rows)


def by_department(inp: dict, cut: float = POINTS[0]) -> pd.DataFrame:
    """Where a cut in the exit rate pays: hires and transition cost saved, and staff-over-demand cost added, by
    department. People move only within their department, so the company-wide cut read department by department is
    what a cut in that department alone would do (HR's demand follows the others', a second-order exception)."""
    h = inp["base_exit"]
    x = -math.log(1 - (1 - math.exp(-h) - cut)) / h
    a, z = engine.run(inp), engine.run(inp, {"exit_x": x})
    out: dict[str, dict] = {d: {"hires_saved": 0.0, "transition_saved": 0.0, "surplus_added": 0.0}
                            for d in C.DEPARTMENTS}
    lv = engine.LEVERS
    for i, c in enumerate(inp["cells"]):
        per_hire = inp["cost_per_hire"][c["country"]] + c["hire_months"] * lv["hire_months_x"] / 12 * c["cost"] \
            * lv["premium"]
        o = out[c["department"]]
        for k in range(len(C.YEARS)):
            saved = a["hires"][k][i] - z["hires"][k][i]
            o["hires_saved"] += saved
            o["transition_saved"] += saved * per_hire
            o["surplus_added"] += (max(0.0, z["headcount"][k][i] - z["demand"][k][i])
                                   - max(0.0, a["headcount"][k][i] - a["demand"][k][i])) * c["cost"]
    t = pd.DataFrame.from_dict(out, orient="index")
    t.index.name = "department"
    t["net"] = t["transition_saved"] - t["surplus_added"]
    return t.reset_index()


def run(inp: dict, b: dict) -> dict:
    return {"base": totals(inp), "tornado": tornado(inp, b), "retention": retention(inp), "swing": exit_swing(b),
            "by_department": by_department(inp)}
