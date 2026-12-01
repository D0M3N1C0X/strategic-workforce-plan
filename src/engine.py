"""
The plan in expected values: the same arithmetic in Python (here), in the Excel model's formulas and in the browser
tool's JavaScript, so the three can be checked against each other to the last cent.

The simulation (supply.py, demand.py) draws each person's fate 2,000 times. This engine follows expected numbers
instead, cell by cell, with the same rules:

- **Year one** keeps the three tenure bands, each with the exit multiplier its people have on average over the year
  (``band_multiplier``); after a year everyone is past their first, so later years use the baseline alone.
- **Exits and promotions** compete: P(exit) = h_e / (h_e + h_p) x (1 - e^-(h_e + h_p)), and the same for promotion;
  promoted people move up one level in the same department and country.
- **Retirements** are the people who reach their statutory pension age in the year, times the chance they are still
  employed (``retirements``), taken off the cell.
- **Demand, hires and cost** as in demand.py: hires solved against the survivors of earlier hires, a hire surviving
  n years with probability e^-(h x (m_first + n - 1)).

What the engine leaves out is the variation: hires at the expected supply are fewer than the average of the hires
over simulated supplies, because a cell with people to spare cannot lend them to one that is short. The report shows
the difference as the cost of uncertainty.

Scenario levers (the tool's sliders): ``exit_x`` scales exit rates, ``growth_x`` the volume growth after FY2027,
``automation`` the yearly cut in Customer Service's first line, ``hire_months_x`` the time to hire.
"""
import json
import math

import numpy as np

import config as C

LEVERS = {"exit_x": 1.0, "growth_x": 1.0, "automation": C.AUTOMATION["rate"], "hire_months_x": 1.0,
          "premium": C.CONTRACTOR_PREMIUM}


def competing(he: float, hp: float) -> tuple[float, float]:
    total = he + hp
    if total <= 0:
        return 0.0, 0.0
    happen = 1 - math.exp(-total)
    return he / total * happen, hp / total * happen


def run(inp: dict, levers: dict | None = None) -> dict:
    """The expected plan for a set of levers. Plain floats, in the order the workbook's formulas use."""
    lv = {**LEVERS, **(levers or {})}
    cells, years = inp["cells"], C.YEARS
    n = len(cells)
    index = {(c["country"], c["department"], c["level"]): i for i, c in enumerate(cells)}
    up = [index.get((c["country"], c["department"], C.LEVELS[min(C.LEVELS.index(c["level"]) + 1, 5)])) for c in cells]
    base = inp["base_exit"] * lv["exit_x"]
    supply = []
    # year one, by tenure band
    s0 = [0.0] * n
    for i, c in enumerate(cells):
        hp = inp["promotion"][c["level"]]
        for b, count in enumerate(c["bands"]):
            pe, pp = competing(base * inp["band_multiplier"][b], hp)
            s0[i] += count * (1 - pe - pp)
            if up[i] != i:
                s0[up[i]] += count * pp
            else:
                s0[i] += count * pp
    s0 = [max(0.0, s0[i] - cells[i]["retirements"][0]) for i in range(n)]
    supply.append(s0)
    for k in range(1, len(years)):
        prev, nxt = supply[-1], [0.0] * n
        for i, c in enumerate(cells):
            pe, pp = competing(base, inp["promotion"][c["level"]])
            nxt[i] += prev[i] * (1 - pe - pp)
            if up[i] != i:
                nxt[up[i]] += prev[i] * pp
            else:
                nxt[i] += prev[i] * pp
        supply.append([max(0.0, nxt[i] - cells[i]["retirements"][k]) for i in range(n)])
    # demand
    demand = [[c["today"] * (1 + inp["plan_target"][c["department"]]) for c in cells]]
    hr = [c["department"] == C.RATIO_DEPARTMENT for c in cells]
    for _ in range(1, len(years)):
        prev = demand[-1]
        d = []
        for i, c in enumerate(cells):
            dep = c["department"]
            g = (1 + inp["volume"][dep] * lv["growth_x"]) / (1 + inp["productivity"][dep])
            automated = dep == C.AUTOMATION["department"] and c["level"] in C.AUTOMATION["levels"]
            auto = (1 - lv["automation"]) if automated else 1.0
            d.append(prev[i] * g * auto)
        rest = sum(d[i] for i in range(n) if not hr[i])
        d = [inp["hr_share"][i] * inp["hr_ratio"] * rest if hr[i] else d[i] for i in range(n)]
        demand.append(d)
    # hires and cost
    surv = [math.exp(-base * (inp["hire_first_multiplier"] + j)) for j in range(len(years))]
    hires, head, out = [], [], []
    for k, y in enumerate(years):
        h = []
        for i in range(n):
            kept = sum(hires[j][i] * surv[k - j] for j in range(k))
            h.append(max(0.0, (demand[k][i] - supply[k][i] - kept) / surv[0]))
        hires.append(h)
        hd = [supply[k][i] + sum(hires[j][i] * surv[k - j] for j in range(k + 1)) for i in range(n)]
        head.append(hd)
        cost = [c["cost"] for c in cells]
        out.append({"year": y, "supply": sum(supply[k]), "demand": sum(demand[k]), "hires": sum(h),
                    "headcount": sum(hd),
                    "people_cost": sum(hd[i] * cost[i] for i in range(n)),
                    "hiring_cost": sum(h[i] * inp["cost_per_hire"][cells[i]["country"]] for i in range(n)),
                    "contractor_cost": sum(h[i] * cells[i]["hire_months"] * lv["hire_months_x"] / 12 * cost[i]
                                           * lv["premium"] for i in range(n)),
                    "surplus": sum(max(0.0, hd[i] - demand[k][i]) for i in range(n)),
                    "surplus_cost": sum(max(0.0, hd[i] - demand[k][i]) * cost[i] for i in range(n))})
    return {"years": out, "supply": supply, "demand": demand, "hires": hires, "headcount": head, "survival": surv}


def inputs(d: dict) -> dict:
    """Everything the engine needs, from the simulation's own inputs: cells with today's staff by tenure band,
    expected retirements, loaded cost and time to hire; the rates; the demand drivers."""
    import supply
    import wcm
    sp = d["supply"]
    people, r = sp["today"], sp["rates"]
    tb = supply.band(people["tenure_years"])
    mult = supply.multiplier(people["tenure_years"], 1.0, r.multipliers)
    band_m = [float(mult[tb == b].mean()) for b in range(3)]
    # expected retirements: people reaching their pension age in year k, times the chance they are still here
    hp = np.array([r.level_promo.get(lv, 0.0) for lv in people["level"]])
    he = r.flat_base * mult
    pension = sp["pension_years"]
    stay_first = np.exp(-(he + hp))
    stay_later = math.exp(-r.flat_base)
    hm = d["hire_months"].set_index(["country", "department"])["months"]
    today = sp["today_cells"]
    hr_mask = today.index.get_level_values(1) == C.RATIO_DEPARTMENT
    cells = []
    for key in today.index:
        c, dep, lv = key
        m = ((people["country"] == c) & (people["department"] == dep) & (people["level"] == lv)).to_numpy()
        bands = [int((m & (tb == b)).sum()) for b in range(3)]
        ret = []
        for k in range(len(C.YEARS)):
            reach = m & (pension > k) & (pension <= k + 1) | (m & (k == 0) & (pension == 0))
            alive = stay_first[reach] * (stay_later ** max(0, k - 1)) if k else np.ones(reach.sum())
            ret.append(round(float(alive.sum()), 6))
        cells.append({"country": c, "department": dep, "level": lv, "today": int(today[key]), "bands": bands,
                      "retirements": ret, "cost": round(float(d["cost_per_head"][key]), 2),
                      "hire_months": float(hm[(c, dep)])})
    hr_total = float(today[hr_mask].sum())
    return {"cells": cells, "base_exit": float(r.flat_base), "band_multiplier": band_m,
            "hire_first_multiplier": float(supply.time_in_bands(np.array([0.0]), np.array([1.0]))[0]
                                           @ r.multipliers),
            "promotion": {lv: float(r.level_promo.get(lv, 0.0)) for lv in C.LEVELS},
            "plan_target": dict(wcm.CONFIG.PLAN_TARGET), "volume": dict(C.VOLUME), "productivity": dict(C.PRODUCTIVITY),
            "hr_ratio": hr_total / float(today[~hr_mask].sum()),
            "hr_share": [float(today[k] / hr_total) if k[1] == C.RATIO_DEPARTMENT else 0.0 for k in today.index],
            "cost_per_hire": dict(wcm.CONFIG.COST_PER_HIRE)}


def write_inputs(inp: dict, path) -> None:
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(inp, indent=1, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    import demand
    d = demand.plan(500)
    inp = inputs(d)
    e = run(inp)
    for row, sim in zip(e["years"], d["years"].to_dict("records"), strict=True):
        print(row["year"], "supply", round(row["supply"], 1), "vs", round(sim["supply"], 1),
              "hires", round(row["hires"], 1), "vs", round(sim["hires"], 1),
              "demand", round(row["demand"], 1), "vs", round(sim["demand"], 1))


# Scenarios the browser tool's JavaScript is checked on: the base case and one move of each lever.
CASES = [("Base", {}), ("High attrition", {"exit_x": 1.3}), ("Fast growth", {"growth_x": 2.0}),
         ("No automation", {"automation": 0.0}), ("Tight market", {"hire_months_x": 1.5, "premium": 1.6}),
         ("Everything at once", {"exit_x": 0.8, "growth_x": 0.5, "automation": 0.15, "hire_months_x": 0.7})]


def web_inputs(inp: dict) -> dict:
    """The inputs as the page reads them: the engine's, with the constants JavaScript cannot import from config."""
    return {**inp, "ratio_department": C.RATIO_DEPARTMENT, "automation_department": C.AUTOMATION["department"],
            "automation_levels": list(C.AUTOMATION["levels"]), "levers": LEVERS, "years": C.YEARS}


def vectors(inp: dict) -> dict:
    cases = []
    for name, lv in CASES:
        r = run(inp, lv)
        cases.append({"name": name, "levers": lv, "years": r["years"], "supply": r["supply"], "demand": r["demand"],
                      "hires": r["hires"]})
    return {"cases": cases}
