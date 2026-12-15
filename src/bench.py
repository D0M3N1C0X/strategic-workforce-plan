"""
Leadership bench: can the organisation fill its own management posts?

The plan's engine promotes people at each level's historical rate and buys whatever is left. A succession review asks
the question the other way round: when a management post falls vacant, is there someone ready below it, in the same
site and department? This module answers it for the three management levels (L4 to L6) over the plan's three years.

- **Ready.** A person is a ready successor for the level above when rated 4 or 5 and at least two years in their
  level (`READY`); people rated 4 or 5 with less time become ready when they reach two years. The definition is
  illustrative, and a looser one (rated 3 or more) is run alongside to show how much the answer depends on it.
- **Vacancies.** Posts at each management level follow the plan's demand for that site, department and level
  (engine.run). Each year, people leave at the plan's own exit rate (one baseline times the tenure multiplier); posts
  above the people left are vacancies. They are filled from the top down: L6 from ready L5s, L5 from ready L4s, L4 from
  ready L3s, the longest-ready first; a promotion opens a post at the level below, filled the same way. What is left
  is bought outside. Someone promoted is not ready again within the horizon.
- **Chance.** Exits are drawn 2,000 times (seed BENCH_SEED, its own, so nothing else in the plan moves), with counts
  by group: incumbents, ready successors by the year they become ready, and the year's external hires, who leave at
  the new joiner's rate.
- **Bench targets.** For each site and department with director (L6) or head (L5) posts, the number of today's
  people one level below who would have to be ready now for the chance of buying that level from outside to fall
  under BENCH_RISK.
- **Value.** A post filled from inside moves the vacancy one level down, where contractor cover costs less: the
  saving is the cover the plan prices (time to hire x premium x loaded cost) at the level, less the same at the level
  below. Recruiting cost per hire is the same either way and is left out.

Retirements are left out (about four people in three years, section 3); so are moves between sites and departments.
"""
import math

import numpy as np
import pandas as pd

import config as C
import supply

MANAGEMENT = ["L4", "L5", "L6"]
READY = {"strict": (4, 24), "loose": (3, 24)}     # (lowest rating, months in level) to be ready for the next level
BENCH_SEED = 2030
BENCH_SIMS = 2000
BENCH_RISK = 0.20          # bench target: the chance of buying a director or head from outside falls under this
MAX_EXTRA = 6              # the most extra ready successors a bench target looks for


def _people(d: dict) -> pd.DataFrame:
    p = d["supply"]["today"].copy()
    src = pd.read_csv(C.SOURCE_EMPLOYEES, usecols=["employee_id", "performance_rating", "months_since_promotion"])
    p = p.drop(columns=[c for c in ("performance_rating", "months_since_promotion") if c in p.columns])
    return p.merge(src, on="employee_id", how="left", validate="one_to_one")


def ready_year(p: pd.DataFrame, rule: str) -> np.ndarray:
    """The plan year (0, 1, 2) in which each person is first ready for the level above, or -1 if not within the
    horizon or already at the top."""
    rating, months = READY[rule]
    wait = np.maximum(0, months - p["months_since_promotion"].to_numpy())
    year = np.ceil(wait / 12).astype(int)
    ok = (p["performance_rating"].to_numpy() >= rating) & (year < len(C.YEARS)) & (p["level"].to_numpy() != "L6")
    return np.where(ok, year, -1)


def setup(d: dict, inp: dict, ex: dict, rule: str = "strict") -> dict:
    """Groups for the simulation, by site and department: per level L3 to L6, people not ready (with their mean exit
    probability for each plan year) and ready successors by the year they become ready; the posts by year."""
    p = _people(d)
    r = d["supply"]["rates"]
    ry = ready_year(p, rule)
    tenure = p["tenure_years"].to_numpy()
    pe = np.stack([1 - np.exp(-r.flat_base * supply.multiplier(tenure + k, 1.0, r.multipliers))
                   for k in range(len(C.YEARS))], axis=1)
    posts = {}
    for i, c in enumerate(inp["cells"]):
        if c["level"] in MANAGEMENT:
            posts[(c["country"], c["department"], c["level"])] = [int(round(ex["demand"][k][i]))
                                                                 for k in range(len(C.YEARS))]
    # a hire's exit probability in the first, second and third year after joining
    new_pe = [1 - math.exp(-r.flat_base * float(supply.multiplier(np.array([float(k)]), 1.0, r.multipliers)[0]))
              for k in range(len(C.YEARS))]
    units = {}
    for (c, dep), g in p.groupby(["country", "department"]):
        lv = {}
        for level in ["L3", *MANAGEMENT]:
            m = (g["level"] == level).to_numpy()
            ix = g.index[m]
            groups = []
            for t in (-1, 0, 1, 2):
                sel = ix[ry[ix] == t]
                if len(sel):
                    groups.append({"ready": t, "n": len(sel), "pe": pe[sel].mean(axis=0).tolist(),
                                   "women": int((p.loc[sel, "gender"] == "F").sum())})
            lv[level] = groups
        units[(c, dep)] = {"levels": lv, "posts": {L: posts.get((c, dep, L), [0] * len(C.YEARS)) for L in MANAGEMENT}}
    return {"units": units, "new_pe": new_pe, "long_pe": 1 - math.exp(-r.flat_base), "people": p, "ready_year": ry}


def simulate_unit(unit: dict, new_pe: list[float], long_pe: float, sims: int, rng: np.random.Generator,
                  extra: dict[str, int] | None = None) -> dict:
    """One site and department, sims times. extra: {level: n} of today's people at that level made ready now (taken
    from those not ready). Returns arrays over the simulations: vacancies, internal and external fills by level."""
    extra = extra or {}
    K = len(C.YEARS)
    # state: per level, a list of [ready year, counts over sims, exit prob by year]
    state = {}
    for level, groups in unit["levels"].items():
        gs = [[g["ready"], np.full(sims, g["n"], dtype=np.int64), g["pe"]] for g in groups]
        add = extra.get(level, 0)
        if add:
            nr = next((g for g in gs if g[0] == -1), None)
            take = min(add, int(nr[1][0])) if nr is not None else 0
            if take:
                nr[1] -= take
                gs.append([0, np.full(sims, take, dtype=np.int64), nr[2]])
        state[level] = gs
    out = {L: {"vacancies": np.zeros(sims, np.int64), "internal": np.zeros(sims, np.int64),
               "external": np.zeros(sims, np.int64)} for L in MANAGEMENT}
    for k in range(K):
        for level in state:
            kept = []
            for g in state[level]:
                if g[1].any():
                    g[1] = g[1] - rng.binomial(g[1], g[2][k])
                kept.append(g)
            state[level] = kept
        for L in reversed(MANAGEMENT):
            below = C.LEVELS[C.LEVELS.index(L) - 1]
            have = sum(g[1] for g in state[L])
            vac = np.maximum(0, unit["posts"][L][k] - have)
            # ready successors, longest-ready first
            pool = sorted([g for g in state[below] if 0 <= g[0] <= k], key=lambda g: g[0])
            need = vac.copy()
            internal = np.zeros(sims, np.int64)
            for g in pool:
                t = np.minimum(need, g[1])
                g[1] = g[1] - t
                need -= t
                internal += t
            external = need
            joined = [0.0] * (k + 1) + [new_pe[j - k - 1] for j in range(k + 1, K)]
            state[L].append([-1, internal, [long_pe] * K])
            state[L].append([-1, external, joined])
            o = out[L]
            o["vacancies"] += vac
            o["internal"] += internal
            o["external"] += external
    return out


def run(d: dict, inp: dict, ex: dict, sims: int = BENCH_SIMS) -> dict:
    res = {}
    for rule in READY:
        s = setup(d, inp, ex, rule)
        rng = np.random.default_rng(BENCH_SEED)
        rows = []
        for (c, dep), unit in s["units"].items():
            o = simulate_unit(unit, s["new_pe"], s["long_pe"], sims, rng)
            for L in MANAGEMENT:
                v = o[L]
                rows.append({"country": c, "department": dep, "level": L,
                             "posts_today": sum(g["n"] for g in unit["levels"][L]),
                             "ready_now": sum(g["n"] for g in unit["levels"][C.LEVELS[C.LEVELS.index(L) - 1]]
                                              if g["ready"] == 0),
                             "ready_later": sum(g["n"] for g in unit["levels"][C.LEVELS[C.LEVELS.index(L) - 1]]
                                                if g["ready"] > 0),
                             "vacancies": float(v["vacancies"].mean()), "internal": float(v["internal"].mean()),
                             "external": float(v["external"].mean()),
                             "p_external": float((v["external"] > 0).mean())})
        res[rule] = {"units": pd.DataFrame(rows), "setup": s}
    return res


def bench_targets(d: dict, inp: dict, ex: dict, sims: int = BENCH_SIMS) -> pd.DataFrame:
    """For each site and department with director (L6) posts, the extra ready-now successors needed at L5 for the
    chance of buying a director from outside over three years to fall under BENCH_RISK (strict readiness). None when
    no number up to MAX_EXTRA, or up to the L5s not yet ready, gets there."""
    s = setup(d, inp, ex, "strict")
    rows = []
    for (c, dep), unit in s["units"].items():
        for L in ["L6"]:
            if not unit["posts"][L][-1] and not sum(g["n"] for g in unit["levels"][L]):
                continue
            below = C.LEVELS[C.LEVELS.index(L) - 1]
            not_ready = sum(g["n"] for g in unit["levels"][below] if g["ready"] == -1)
            found = None
            risk0 = None
            for b in range(0, MAX_EXTRA + 1):
                if b > not_ready:
                    break
                o = simulate_unit(unit, s["new_pe"], s["long_pe"], sims, np.random.default_rng(BENCH_SEED + 1),
                                  {below: b})
                risk = float((o[L]["external"] > 0).mean())
                if b == 0:
                    risk0 = risk
                if risk < BENCH_RISK:
                    found = b
                    break
            rows.append({"country": c, "department": dep, "level": L,
                         "posts": sum(g["n"] for g in unit["levels"][L]), "posts_2029": unit["posts"][L][-1],
                         "below": sum(g["n"] for g in unit["levels"][below]),
                         "ready_now": sum(g["n"] for g in unit["levels"][below] if g["ready"] == 0),
                         "risk_now": risk0, "extra_ready_needed": found})
    return pd.DataFrame(rows)


def women(setup_: dict) -> dict:
    """Women's share of today's posts at each management level, and of the ready-now successors for it."""
    out = {}
    for L in MANAGEMENT:
        below = C.LEVELS[C.LEVELS.index(L) - 1]
        posts = [g for u in setup_["units"].values() for g in u["levels"][L]]
        ready = [g for u in setup_["units"].values() for g in u["levels"][below] if g["ready"] == 0]
        out[L] = (sum(g["women"] for g in posts) / sum(g["n"] for g in posts),
                  sum(g["women"] for g in ready) / sum(g["n"] for g in ready))
    return out


def value(units: pd.DataFrame, inp: dict) -> float:
    """Contractor cover saved over three years when a management post is filled from inside: the vacancy moves one
    level down. Premium as in the plan."""
    cost = {(c["country"], c["department"], c["level"]): (c["cost"], c["hire_months"]) for c in inp["cells"]}
    total = 0.0
    for t in units.itertuples(index=False):
        hi, months = cost[(t.country, t.department, t.level)]
        lo, _ = cost[(t.country, t.department, C.LEVELS[C.LEVELS.index(t.level) - 1])]
        total += t.internal * months / 12 * C.CONTRACTOR_PREMIUM * (hi - lo)
    return total
