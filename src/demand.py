"""
Demand, the gap, and how to close it.

**Demand** is the headcount the business needs by cell at the end of each year. FY2027 is workforce-cost-model's
headcount plan (PLAN_TARGET, by department), applied to today's staff, so the two repositories plan the same year the
same way. FY2028 and FY2029 follow the business's drivers in config.py: work volume, productivity, and automation of
Customer Service's first two levels; HR keeps today's ratio to the rest of the organisation.

**The gap** is demand minus supply (supply.py). It closes three ways:

- **Buy**: hire. Hires leave too, at the new joiner's rate (supply's first-year multiplier), so the hires needed are
  solved year by year against the survivors of earlier hires. Each hire costs workforce-cost-model's cost per hire.
- **Borrow**: a contractor covers each vacancy while it is open, at CONTRACTOR_PREMIUM times the loaded cost. How
  long it stays open depends on the market: workforce-cost-model's time to hire scaled by Eurostat's job vacancy
  rate for the department's sector in the country (sources.hire_months).
- **Not backfill**: where supply exceeds demand, the surplus is left to leave on its own; until it does, it costs.

Moving people between cells (build) comes from the skills they share (skills.py); here promotions are in supply.
Costs are workforce-cost-model's employer-cost rules, on each cell's average pay today.
"""
import numpy as np
import pandas as pd

import config as C
import sources
import supply
import wcm

FULL = pd.MultiIndex.from_product([C.COUNTRIES, C.DEPARTMENTS, C.LEVELS], names=["country", "department", "level"])


def demand(today: pd.Series) -> pd.DataFrame:
    """Headcount needed by cell, FY2027 to FY2029."""
    today = today.reindex(FULL, fill_value=0).astype(float)
    dept = today.index.get_level_values("department")
    lvl = today.index.get_level_values("level")
    plan = np.array([wcm.CONFIG.PLAN_TARGET[d] for d in dept])
    out = {C.YEARS[0]: today * (1 + plan)}
    grow = np.array([(1 + C.VOLUME[d]) / (1 + C.PRODUCTIVITY[d]) for d in dept])
    auto = np.where((dept == C.AUTOMATION["department"]) & np.isin(lvl, C.AUTOMATION["levels"]),
                    1 - C.AUTOMATION["rate"], 1.0)
    hr = dept == C.RATIO_DEPARTMENT
    ratio = today[hr].sum() / today[~hr].sum()
    share = today[hr] / today[hr].sum()
    for k in range(1, len(C.YEARS)):
        d = out[C.YEARS[k - 1]] * grow * auto
        d[hr] = share.to_numpy() * ratio * d[~hr].sum()
        out[C.YEARS[k]] = d
    return pd.DataFrame(out)


def survival(r: supply.Rates, years_: int) -> np.ndarray:
    """Share of a year's hires still here after 1, 2, ... years at the chosen rule's rates (hired at tenure 0)."""
    s = []
    for n in range(1, years_ + 1):
        h = r.flat_base * supply.time_in_bands(np.array([0.0]), np.array([float(n)])) @ r.multipliers
        s.append(float(np.exp(-h[0])))
    return np.array(s)


def hires(dem: pd.DataFrame, sup: pd.DataFrame, surv: np.ndarray) -> pd.DataFrame:
    """Hires a year by cell so that supply plus surviving hires meets demand; none where supply already covers it."""
    out = pd.DataFrame(0.0, index=dem.index, columns=C.YEARS)
    for k, y in enumerate(C.YEARS):
        kept = sum(out[C.YEARS[j]] * surv[k - j] for j in range(k))
        out[y] = ((dem[y] - sup[y] - kept) / surv[0]).clip(lower=0)
    return out


def cost_per_head(people: pd.DataFrame) -> pd.Series:
    """Loaded annual cost of one person by cell: today's average pay there (full-time pay times FTE), with
    workforce-cost-model's on-costs. A cell with nobody today takes its country and department's average."""
    p = people.assign(pay=people["base_salary_eur"].astype(float) * people["fte"].astype(float))
    cell = p.groupby(["country", "department", "level"])["pay"].mean().reindex(FULL)
    parent = p.groupby(["country", "department"])["pay"].mean()
    for key in cell.index[cell.isna()]:
        cell[key] = parent.get(key[:2], p["pay"].mean())
    return pd.Series([wcm.loaded(c, cell[(c, d, lv)], lv) for c, d, lv in cell.index], index=cell.index)


def plan(sims: int = C.SIMULATIONS) -> dict:
    p = supply.project(sims)
    s = p["supply"]
    cells = s[s["country"] != "All"].set_index(["country", "department", "level", "year"])
    sup = cells["supply"].unstack("year")[C.YEARS].reindex(FULL)
    dem = demand(p["today_cells"])
    surv = survival(p["rates"], len(C.YEARS))
    # Hires are solved for each simulated supply, then averaged: no hires where supply covers demand makes the hires
    # at the average supply lower than the average of the hires, so the central figure comes from the simulations too.
    runs, heads, surpluses = [], [], []
    for j in range(len(p["simulations"][0])):
        one = pd.DataFrame({y: p["simulations"][k][j] for k, y in enumerate(C.YEARS)}, index=FULL)
        hj = hires(dem, one, surv)
        head_j = one + pd.DataFrame({y: sum(hj[C.YEARS[i]] * surv[k - i] for i in range(k + 1))
                                     for k, y in enumerate(C.YEARS)})
        runs.append(hj)
        heads.append(head_j)
        surpluses.append((head_j - dem).clip(lower=0))
    h, head, surplus = (sum(x) / len(x) for x in (runs, heads, surpluses))
    totals = pd.DataFrame([r.sum() for r in runs])
    h_low = totals.quantile((1 - C.INTERVAL) / 2)
    h_high = totals.quantile(1 - (1 - C.INTERVAL) / 2)
    cph = cost_per_head(p["today"])
    country = h.index.get_level_values("country")
    per_hire = np.array([wcm.CONFIG.COST_PER_HIRE[c] for c in country])
    hm = sources.hire_months().set_index(["country", "department"])["months"]
    months = np.array([hm[(c, d)] for c, d in zip(country, h.index.get_level_values("department"), strict=True)]) / 12
    years = []
    for y in C.YEARS:
        years.append({"year": y, "demand": float(dem[y].sum()), "supply": float(sup[y].sum()),
                      "gap": float((dem[y] - sup[y]).sum()), "hires": float(h[y].sum()),
                      "hires_low": float(h_low[y]), "hires_high": float(h_high[y]),
                      "surplus": float(surplus[y].sum()),
                      "people_cost": float((head[y] * cph).sum()),
                      "hiring_cost": float((h[y] * per_hire).sum()),
                      "contractor_cost": float((h[y] * months * cph * C.CONTRACTOR_PREMIUM).sum()),
                      "surplus_cost": float((surplus[y] * cph).sum())})
    by_dept = pd.DataFrame({
        "today": p["today_cells"].reindex(FULL).groupby(level="department").sum(),
        **{f"demand_{y}": dem[y].groupby(level="department").sum() for y in C.YEARS},
        **{f"supply_{y}": sup[y].groupby(level="department").sum() for y in C.YEARS},
        "hires": h.sum(axis=1).groupby(level="department").sum(),
        f"surplus_{C.YEARS[-1]}": surplus[C.YEARS[-1]].groupby(level="department").sum(),
    }).reindex(C.DEPARTMENTS)
    return {"supply": p, "demand": dem, "hire_months": sources.hire_months(), "hires": h, "headcount": head,
            "surplus": surplus, "cost_per_head": cph,
            "survival": surv, "years": pd.DataFrame(years), "by_department": by_dept}


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    o = plan(500)
    print(o["years"].round(0).to_string(index=False))
    print(o["by_department"].round(0))
    print("survival of hires", o["survival"].round(3))
