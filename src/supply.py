"""
Supply: who of today's staff is still here, and where, at the end of each of the next three years.

A Markov model on the organisation's own history. Each person sits in a cell (country, department, level); each year
they leave, are promoted to the next level in the same department, or stay. The rates come from the twelve months of
history the file holds (FY2026): exits from the exit dates, promotions from the date of the last promotion.

- **Small cells borrow strength.** A cell of eight people with one leaver does not get a 12.5% rate: its rate takes
  SHRINK person-years from its parent (country and department), an empirical Bayes estimate.
- **New joiners leave more.** The exit rate is a cell baseline times a tenure multiplier (first year against later),
  estimated from the same history; as the cohort ages in the projection, the multiplier fades.
- **Tested before it is used.** The rules, estimated on July-December 2025 only, project 31 December 2025's staff to
  30 June 2026 and are scored against what happened, against simpler rules; the interval's coverage is checked on
  the same run.

Supply here is the staff the employer already has: hires are the answer to the gap (demand.py), not part of supply.
Retirements come from statutory pension ages read at source (sources.py): a person still here leaves in the year
they reach theirs. Internal moves between departments come from the skills adjacency (skills.py).
"""
import hashlib
from dataclasses import dataclass
from datetime import date

import numpy as np
import pandas as pd

import config as C


def verify() -> None:
    if hashlib.sha256(C.SOURCE_EMPLOYEES.read_bytes()).hexdigest() != C.SOURCE_SHA256:
        raise SystemExit(f"{C.SOURCE_EMPLOYEES} does not match the pinned checksum; copy it again from "
                         f"{C.SOURCE_REPO} at {C.SOURCE_COMMIT}")


def months_before(d: date, months: int) -> date:
    y, m = divmod(d.year * 12 + d.month - 1 - months, 12)
    return date(y, m + 1, min(d.day, 28))


def employees() -> pd.DataFrame:
    """The roster with the dates the model needs: hire, exit, and the last promotion, rebuilt from the months since
    it (counted to the snapshot for those still employed, to the exit date for leavers)."""
    verify()
    e = pd.read_csv(C.SOURCE_EMPLOYEES, keep_default_na=False)
    e["hire"] = pd.to_datetime(e["hire_date"]).dt.date
    e["exit"] = [date.fromisoformat(x) if x else None for x in e["exit_date"]]
    last = []
    for t in e.itertuples(index=False):
        end = t.exit or C.SNAPSHOT
        promo = months_before(end, int(t.months_since_promotion))
        last.append(promo if int(t.months_since_promotion) < int(t.tenure_months) else None)
    e["last_promotion"] = last
    return e


def level_below(level: str) -> str:
    return C.LEVELS[C.LEVELS.index(level) - 1] if level != C.LEVELS[0] else level


def years(a: date, b: date) -> float:
    return (b - a).days / 365.25


@dataclass
class Period:
    start: date
    end: date


def episodes(e: pd.DataFrame, p: Period) -> pd.DataFrame:
    """Everyone employed at the start of the period: their cell then, tenure then, exposure in years and what
    happened in the period (exit, promotion). A promotion moves the person up one level and ends the exposure in the
    old cell; the second half of the year in the new cell is left out, a small undercount the backtest sees."""
    on = e[(e["hire"] <= p.start) & e["exit"].map(lambda x: x is None or x > p.start)].copy()
    promoted = on["last_promotion"].map(lambda x: x is not None and p.start < x <= p.end)
    on["level_start"] = [level_below(lv) if pr else lv for lv, pr in zip(on["job_level"], promoted, strict=True)]
    left = on["exit"].map(lambda x: x is not None and x <= p.end)
    stop = [min(x for x in (t.exit if lft else None, t.last_promotion if pr else None, p.end) if x is not None)
            for t, lft, pr in zip(on.itertuples(index=False), left, promoted, strict=True)]
    on["exposure"] = [years(p.start, s) for s in stop]
    on["exited"] = left & ~promoted | (left & promoted & (on["exit"] < on["last_promotion"]))
    on["promoted"] = promoted & ~on["exited"]
    on["tenure_years"] = [years(h, p.start) for h in on["hire"]]
    on["new"] = on["tenure_years"] < 1.0
    return on.reset_index(drop=True)


TENURE_BANDS = (0.5, 1.0)          # years: under six months, six to twelve, a year or more


def band(tenure: np.ndarray) -> np.ndarray:
    return np.searchsorted(np.array(TENURE_BANDS), np.asarray(tenure, dtype=float), side="right")


def time_in_bands(t0: np.ndarray, length: np.ndarray) -> np.ndarray:
    """Years each person spends in each tenure band between tenure t0 and t0 + length: a person who starts the
    period at four months spends two of them in the first band, six in the second, the rest in the last."""
    edges = np.array([0.0, *TENURE_BANDS, np.inf])
    t0, t1 = np.asarray(t0, dtype=float), np.asarray(t0, dtype=float) + np.asarray(length, dtype=float)
    return np.stack([np.clip(np.minimum(t1, edges[k + 1]) - np.maximum(t0, edges[k]), 0, None)
                     for k in range(len(edges) - 1)], axis=1)


def multiplier(t0: np.ndarray, horizon: float, m: np.ndarray) -> np.ndarray:
    """The average exit multiplier over the horizon for people starting it at tenure t0."""
    t0 = np.asarray(t0, dtype=float)
    return time_in_bands(t0, np.full(t0.shape, horizon)) @ m / horizon


@dataclass
class Rates:
    exit_cell: dict
    promo_cell: dict
    multipliers: np.ndarray              # exit multiplier by tenure band, the last band = 1
    flat_exit: float
    flat_promo: float

    @property
    def tenure_multiplier(self) -> float:
        return float(self.multipliers[0])


def cell(t) -> tuple:
    return (t.country, t.department, t.level_start)


def estimate(ep: pd.DataFrame, shrink: float = C.SHRINK, tenure: bool = True) -> Rates:
    """Exit and promotion hazards per year by cell, shrunk towards the country-department rate; the exit hazard is
    a baseline times the tenure multiplier for people in their first year."""
    flat_exit = ep["exited"].sum() / ep["exposure"].sum()
    flat_promo = ep["promoted"].sum() / ep["exposure"].sum()
    m = np.ones(len(TENURE_BANDS) + 1)
    spent = time_in_bands(ep["tenure_years"], ep["exposure"])     # exposure split by the band it was spent in
    if tenure:
        at_exit = band(ep["tenure_years"] + ep["exposure"])
        rate = np.array([ep["exited"][at_exit == k].sum() / spent[:, k].sum() for k in range(len(m))])
        m = rate / rate[-1]
    weight = spent @ m                                           # exposure in "baseline person-years"
    ep = ep.assign(weight=weight)
    parent = ep.groupby(["country", "department"]).agg(ex=("exited", "sum"), pr=("promoted", "sum"),
                                                       w=("weight", "sum"), y=("exposure", "sum"))
    cells = ep.groupby(["country", "department", "level_start"]).agg(ex=("exited", "sum"), pr=("promoted", "sum"),
                                                                     w=("weight", "sum"), y=("exposure", "sum"))
    exit_cell, promo_cell = {}, {}
    parent_exit = {k: r.ex / r.w for k, r in parent.iterrows()}
    parent_promo = {k: r.pr / r.y for k, r in parent.iterrows()}
    for (c, d, lv), r in cells.iterrows():
        pe = parent.loc[(c, d)]
        exit_cell[(c, d, lv)] = (r.ex + shrink * pe.ex / pe.w) / (r.w + shrink)
        promo_cell[(c, d, lv)] = 0.0 if lv == C.LEVELS[-1] else (r.pr + shrink * pe.pr / pe.y) / (r.y + shrink)
    rates = Rates(exit_cell, promo_cell, m, flat_exit, flat_promo)
    rates.parent_exit, rates.parent_promo = parent_exit, parent_promo
    rates.flat_base = float(ep["exited"].sum() / ep["weight"].sum())
    rates.n_exit, rates.n_promo = int(ep["exited"].sum()), int(ep["promoted"].sum())
    by_level = ep.groupby("level_start").agg(pr=("promoted", "sum"), y=("exposure", "sum"))
    rates.level_promo = {lv: (0.0 if lv == C.LEVELS[-1] else float(r_.pr / r_.y)) for lv, r_ in by_level.iterrows()}
    return rates


def hazards(people: pd.DataFrame, r: Rates, method: str, horizon: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """Per person, the yearly exit and promotion hazards under a method, averaged over the horizon (the tenure
    multiplier fades as people pass six months and a year)."""
    if method == "flat":
        n = len(people)
        return np.full(n, r.flat_exit), np.full(n, r.flat_promo) * (people["level"] != C.LEVELS[-1]).to_numpy()
    if method == "pooled":
        # one exit baseline for everyone, times the tenure multiplier; one promotion rate (none at the top level)
        ex = np.full(len(people), r.flat_base) * multiplier(people["tenure_years"], horizon, r.multipliers)
        pr = np.full(len(people), r.flat_promo) * (people["level"] != C.LEVELS[-1]).to_numpy()
        return ex, pr
    if method == "parent":
        keys = list(zip(people["country"], people["department"], strict=True))
        ex = (np.array([r.parent_exit.get(k, r.flat_exit) for k in keys])
              * multiplier(people["tenure_years"], horizon, r.multipliers))
        top = (people["level"] != C.LEVELS[-1]).to_numpy()
        pr = np.array([r.parent_promo.get(k, r.flat_promo) for k in keys]) * top
        return ex, pr
    keys = list(zip(people["country"], people["department"], people["level"], strict=True))
    ex = np.array([r.exit_cell.get(k, r.flat_exit) for k in keys])
    pr = np.array([r.promo_cell.get(k, r.flat_promo if k[2] != C.LEVELS[-1] else 0.0) for k in keys])
    ex = ex * multiplier(people["tenure_years"], horizon, r.multipliers)
    return ex, pr


def probabilities(ex: np.ndarray, pr: np.ndarray, horizon: float) -> tuple[np.ndarray, np.ndarray]:
    """Competing risks over the horizon: P(exit), P(promotion), with constant hazards."""
    total = ex + pr
    happen = 1 - np.exp(-total * horizon)
    with np.errstate(invalid="ignore", divide="ignore"):
        p_exit = np.where(total > 0, ex / total * happen, 0.0)
        p_promo = np.where(total > 0, pr / total * happen, 0.0)
    return p_exit, p_promo


def at(e: pd.DataFrame, d: date) -> pd.DataFrame:
    """Who is employed on a day, with their level that day and tenure."""
    on = e[(e["hire"] <= d) & e["exit"].map(lambda x: x is None or x > d)].copy()
    later = on["last_promotion"].map(lambda x: x is not None and x > d)
    on["level"] = [level_below(lv) if p else lv for lv, p in zip(on["job_level"], later, strict=True)]
    on["tenure_years"] = [years(h, d) for h in on["hire"]]
    return on.reset_index(drop=True)


def expected_cells(people: pd.DataFrame, p_exit: np.ndarray, p_promo: np.ndarray) -> pd.Series:
    """Expected headcount per cell at the horizon: stayers keep their cell, promoted people move up one level."""
    stay = 1 - p_exit - p_promo
    up = [C.LEVELS[min(C.LEVELS.index(lv) + 1, len(C.LEVELS) - 1)] for lv in people["level"]]
    a = pd.DataFrame({"country": people["country"], "department": people["department"], "level": people["level"],
                      "n": stay})
    b = pd.DataFrame({"country": people["country"], "department": people["department"], "level": up, "n": p_promo})
    return pd.concat([a, b]).groupby(["country", "department", "level"])["n"].sum()


def scales(r: "Rates", sims: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Uncertainty in the rates themselves: each simulation draws the number of exits and promotions the history
    could have shown (Poisson around what it did show) and scales the rates by it. Without this the interval holds
    chance only, and is too narrow for totals, which move together when a rate moves."""
    ex = rng.poisson(r.n_exit, sims) / r.n_exit
    pr = rng.poisson(r.n_promo, sims) / r.n_promo
    return ex, pr


def simulate_cells(people: pd.DataFrame, ex: np.ndarray, pr: np.ndarray, horizon: float, r: "Rates", sims: int,
                   rng: np.random.Generator) -> pd.DataFrame:
    """Headcount per cell in each simulation: rates scaled by the history's own uncertainty, then one draw per
    person, exit, promotion or stay."""
    s_ex, s_pr = scales(r, sims, rng)
    idx = {k: i for i, k in enumerate(pd.MultiIndex.from_product([C.COUNTRIES, C.DEPARTMENTS, C.LEVELS]))}
    here = np.array([idx[(c, d, lv)] for c, d, lv in zip(people["country"], people["department"], people["level"],
                                                         strict=True)])
    upper = np.array([idx[(c, d, C.LEVELS[min(C.LEVELS.index(lv) + 1, 5)])] for c, d, lv in
                      zip(people["country"], people["department"], people["level"], strict=True)])
    counts = np.zeros((sims, len(idx)))
    for s in range(sims):
        pe, pp = probabilities(ex * s_ex[s], pr * s_pr[s], horizon)
        u = rng.random(len(people))
        gone, promo = u < pe, (u >= pe) & (u < pe + pp)
        stay = ~gone & ~promo
        counts[s] += np.bincount(here[stay], minlength=len(idx))
        counts[s] += np.bincount(upper[promo], minlength=len(idx))
    return pd.DataFrame(counts, columns=pd.MultiIndex.from_tuples(list(idx)))


def actual_cells(e: pd.DataFrame, start: pd.DataFrame, d: date) -> pd.Series:
    """Where the people employed at the start are at day d: their level that day, leavers out."""
    later = at(e, d)
    later = later[later["employee_id"].isin(start["employee_id"])]
    return later.groupby(["country", "department", "level"]).size()


METHODS = {
    "Nobody leaves": None,
    "One rate for all": ("flat", 0.0, False),
    "Each cell's own rate": ("cell", 0.0, False),
    "Cell rate, shrunk": ("cell", C.SHRINK, False),
    "Shrunk, with tenure": ("cell", C.SHRINK, True),
    "Country and department, with tenure": ("parent", 0.0, True),
    "One rate, with tenure": ("pooled", 0.0, True),
}
CHOSEN = "One rate, with tenure"
# The backtest chooses the exit rule. Promotions it cannot judge: the source rebuilds promotion dates from the months
# since the last one, drawn for the whole staff at once, and the first half-year shows three times the second's rate.
# Over three years the level structure matters more than that noise: the projection uses each level's rate over
# the whole year (none at L6).
PROMOTIONS = "each level's own rate over FY2026"


def backtest(sims: int = C.SIMULATIONS) -> dict:
    """Rules estimated on July-December 2025 project 31 December 2025's staff to 30 June 2026."""
    e = employees()
    train = episodes(e, Period(C.WINDOW_START, date(2025, 12, 31)))
    start = at(e, date(2025, 12, 31))
    actual = actual_cells(e, start, C.SNAPSHOT)
    full = pd.MultiIndex.from_product([C.COUNTRIES, C.DEPARTMENTS, C.LEVELS])
    actual = actual.reindex(full, fill_value=0)
    out, expected = {}, {}
    for name, spec in METHODS.items():
        if spec is None:
            exp = start.groupby(["country", "department", "level"]).size().reindex(full, fill_value=0).astype(float)
        else:
            method, k, tenure = spec
            r = estimate(train, k, tenure)
            h = years(date(2025, 12, 31), C.SNAPSHOT)
            ex, pr = hazards(start, r, method, h)
            pe, pp = probabilities(ex, pr, h)
            exp = expected_cells(start, pe, pp).reindex(full, fill_value=0.0)
        expected[name] = exp
        err = (exp - actual).abs()
        out[name] = {"wape": float(err.sum() / actual.sum()), "total_expected": float(exp.sum()),
                     "total_actual": int(actual.sum())}
    # The interval of the chosen method, checked on the same run
    method, k, tenure = METHODS[CHOSEN]
    r = estimate(train, k, tenure)
    ex, pr = hazards(start, r, method, years(date(2025, 12, 31), C.SNAPSHOT))
    sim = simulate_cells(start, ex, pr, years(date(2025, 12, 31), C.SNAPSHOT), r, sims,
                         np.random.default_rng(C.SEED))
    lo, hi = sim.quantile((1 - C.INTERVAL) / 2), sim.quantile(1 - (1 - C.INTERVAL) / 2)
    big = actual.index[(start.groupby(["country", "department", "level"]).size()
                        .reindex(full, fill_value=0) >= 10)]
    inside = ((actual >= lo.reindex(actual.index)) & (actual <= hi.reindex(actual.index)))
    totals = sim.sum(axis=1)
    return {"methods": out, "expected": expected, "actual": actual, "cells": len(big),
            "coverage": float(inside.loc[big].mean()), "total_interval": (float(totals.quantile(0.1)),
                                                                           float(totals.quantile(0.9))),
            "start": len(start), "tenure_multiplier": r.tenure_multiplier, "multipliers": r.multipliers,
            "shrink": {k_: wape_for_shrink(train, start, actual, k_) for k_ in (0, 5, 10, 20, 40, 80, 160)}}


def wape_for_shrink(train, start, actual, k: float) -> float:
    r = estimate(train, k, True)
    h = years(date(2025, 12, 31), C.SNAPSHOT)
    ex, pr = hazards(start, r, "cell", h)
    pe, pp = probabilities(ex, pr, h)
    exp = expected_cells(start, pe, pp).reindex(actual.index, fill_value=0.0)
    return float((exp - actual).abs().sum() / actual.sum())


def project(sims: int = C.SIMULATIONS) -> dict:
    """Today's staff over FY2027-FY2029, with rates estimated on the whole FY2026: a mean and an interval per cell
    and year. Tenure grows one year per step, so the first-year multiplier fades."""
    e = employees()
    r = estimate(episodes(e, Period(C.WINDOW_START, C.SNAPSHOT)))
    people = at(e, C.SNAPSHOT)
    rng = np.random.default_rng(C.SEED)
    full = pd.MultiIndex.from_product([C.COUNTRIES, C.DEPARTMENTS, C.LEVELS])
    level = np.tile(people["level"].to_numpy(), (sims, 1)).astype(object)
    alive = np.ones((sims, len(people)), dtype=bool)
    tenure = people["tenure_years"].to_numpy()
    country, dept = people["country"].to_numpy(), people["department"].to_numpy()
    lvl_idx = {lv: i for i, lv in enumerate(C.LEVELS)}
    ci = np.array([C.COUNTRIES.index(c) for c in country])
    di = np.array([C.DEPARTMENTS.index(d) for d in dept])
    li = np.vectorize(lvl_idx.get)(level).astype(int)
    s_ex, s_pr = scales(r, sims, rng)
    import sources
    pension = sources.pension_years(people)                  # years to the statutory pension age
    retired_mean = []
    promo_by_level = np.array([r.level_promo.get(lv, 0.0) for lv in C.LEVELS])
    sim_cells = []
    rows = []
    for k, year in enumerate(C.YEARS):
        # exits: the chosen rule (CHOSEN), one baseline times the tenure multiplier. Promotions: the year's rate for
        # each level, not one rate for all, which would push L5 into L6 at L1's pace (see PROMOTIONS)
        ex = r.flat_base * multiplier(tenure + k, 1.0, r.multipliers)[None, :] * s_ex[:, None]
        pr = promo_by_level[li] * s_pr[:, None]
        pe, pp = probabilities(ex, pr, 1.0)
        u = rng.random(li.shape)
        gone = (u < pe) & alive
        promo = (u >= pe) & (u < pe + pp) & alive
        alive &= ~gone
        retire = alive & (pension > k) & (pension <= k + 1) | alive & (k == 0) & (pension == 0)
        retired_mean.append(float(retire.sum(axis=1).mean()))
        alive &= ~retire
        li = np.where(promo, np.minimum(li + 1, len(C.LEVELS) - 1), li)
        cell_id = (ci * len(C.DEPARTMENTS) + di) * len(C.LEVELS) + li
        counts = np.stack([np.bincount(cell_id[s][alive[s]], minlength=len(full)) for s in range(sims)])
        sim_cells.append(counts)
        q = np.quantile(counts, [(1 - C.INTERVAL) / 2, 1 - (1 - C.INTERVAL) / 2], axis=0)
        for j, key in enumerate(full):
            rows.append({"year": year, "country": key[0], "department": key[1], "level": key[2],
                         "supply": float(counts[:, j].mean()), "low": float(q[0, j]), "high": float(q[1, j])})
        tot = counts.sum(axis=1)
        rows.append({"year": year, "country": "All", "department": "All", "level": "All",
                     "supply": float(tot.mean()), "low": float(np.quantile(tot, 0.1)),
                     "high": float(np.quantile(tot, 0.9))})
    return {"supply": pd.DataFrame(rows), "today": people, "rates": r, "simulations": sim_cells, "cells": full,
            "retirements": dict(zip(C.YEARS, retired_mean, strict=True)), "pension_years": pension,
            "today_cells": people.groupby(["country", "department", "level"]).size().reindex(full, fill_value=0)}


if __name__ == "__main__":
    b = backtest(500)
    for k, v in b["methods"].items():
        print(f"{k:24} WAPE {v['wape']:.4f}  total {v['total_expected']:.1f} vs {v['total_actual']}")
    print("coverage", round(b["coverage"], 3), "cells", b["cells"], "total interval", b["total_interval"],
          "tenure x", round(b["tenure_multiplier"], 2))
    print("shrink", {k: round(v, 4) for k, v in b["shrink"].items()})
    p = project(500)
    s = p["supply"]
    print(s[s["country"] == "All"])
    print("today", len(p["today"]))
