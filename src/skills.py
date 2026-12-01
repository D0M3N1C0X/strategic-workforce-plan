"""
Skills and internal mobility: which gaps the employer can fill from inside, and what that saves.

Each department and seniority band (L1-L3 junior, L4-L6 senior) is mapped to an occupation of ESCO, the EU's
classification of skills and occupations, with its essential and optional skills as ESCO lists them
(data/sources, fetched by fetch_esco.py). Two roles are close when they share skills: a weighted Jaccard index,
optional skills counting OPTIONAL_WEIGHT of an essential one.

The plan (demand.py) leaves some cells with staff over demand and others hiring. A person can move from the first to
the second when the two roles share at least MOVE_THRESHOLD of their skills, in the same country and at the same
level. Each move avoids a hire (its recruiting cost and the contractor while the vacancy is open) and a year of
overstaffing in the cell left behind, and costs the months of retraining, fewer the closer the roles.
"""
import pandas as pd

import config as C
import demand
import sources
import wcm


def band(level: str) -> str:
    return "junior" if C.LEVELS.index(level) < 3 else "senior"


def occupations() -> pd.DataFrame:
    return pd.read_csv(C.ESCO_OCC_FILE)


def weights() -> dict[str, dict[str, float]]:
    s = pd.read_csv(C.ESCO_SKILLS_FILE)
    s["w"] = s["relation"].map({"essential": 1.0, "optional": C.OPTIONAL_WEIGHT})
    return {occ: g.groupby("skill")["w"].max().to_dict() for occ, g in s.groupby("occupation")}


def similarity(a: dict[str, float], b: dict[str, float]) -> float:
    """Weighted Jaccard: the skills two roles share, over the skills either needs."""
    keys = set(a) | set(b)
    den = sum(max(a.get(k, 0.0), b.get(k, 0.0)) for k in keys)
    return sum(min(a.get(k, 0.0), b.get(k, 0.0)) for k in keys) / den if den else 0.0


def matrix() -> pd.DataFrame:
    o = occupations()
    w = weights()
    keys = [(r.department, r.band) for r in o.itertuples(index=False)]
    uri = dict(zip(keys, o["uri"], strict=True))
    return pd.DataFrame([[similarity(w[uri[a]], w[uri[b]]) for b in keys] for a in keys],
                        index=pd.MultiIndex.from_tuples(keys), columns=pd.MultiIndex.from_tuples(keys))


def shared_skills(a: tuple, b: tuple, n: int = 5) -> list[str]:
    o = occupations().set_index(["department", "band"])
    s = pd.read_csv(C.ESCO_SKILLS_FILE)
    sa = set(s.loc[s["occupation"] == o.loc[a, "uri"], "label"])
    sb = set(s.loc[s["occupation"] == o.loc[b, "uri"], "label"])
    return sorted(sa & sb)[:n]


def moves(d: dict, threshold: float = C.MOVE_THRESHOLD) -> pd.DataFrame:
    """Year by year, people moved from cells over demand to cells hiring, closest roles first. Over the simulations a
    cell can show both (over demand in some, hiring in others): each is netted against the other first."""
    m = matrix()
    cph = d["cost_per_head"]
    hm = sources.hire_months().set_index(["country", "department"])["months"]
    surplus = (d["surplus"] - d["hires"]).clip(lower=0).sort_index()
    hires = (d["hires"] - d["surplus"]).clip(lower=0).sort_index()
    rows = []
    for y in C.YEARS:
        for c in C.COUNTRIES:
            for lv in C.LEVELS:
                b = band(lv)
                routes = sorted(((m.loc[(a, b), (t, b)], a, t) for a in C.DEPARTMENTS for t in C.DEPARTMENTS
                                 if a != t and m.loc[(a, b), (t, b)] >= threshold), reverse=True)
                for sim, a, t in routes:
                    n = min(surplus.loc[(c, a, lv), y], hires.loc[(c, t, lv), y])
                    if n <= 1e-9:
                        continue
                    surplus.loc[(c, a, lv), y] -= n
                    hires.loc[(c, t, lv), y] -= n
                    retrain = C.MAX_RETRAIN_MONTHS * (1 - sim)
                    saved = n * (wcm.CONFIG.COST_PER_HIRE[c]
                                 + hm[(c, t)] / 12 * cph[(c, t, lv)] * C.CONTRACTOR_PREMIUM
                                 + cph[(c, a, lv)])
                    cost = n * retrain / 12 * cph[(c, a, lv)]
                    rows.append({"year": y, "country": c, "level": lv, "from": a, "to": t, "similarity": sim,
                                 "people": n, "retrain_months": retrain, "saved": saved, "retraining_cost": cost,
                                 "net": saved - cost})
    return pd.DataFrame(rows, columns=["year", "country", "level", "from", "to", "similarity", "people",
                                       "retrain_months", "saved", "retraining_cost", "net"])


THRESHOLDS = (0.05, 0.075, 0.10, 0.125, 0.15)


def run(d: dict | None = None) -> dict:
    d = demand.plan() if d is None else d
    mv = moves(d)
    sens = []
    for t in THRESHOLDS:
        x = moves(d, t)
        sens.append({"threshold": t, "people": float(x["people"].sum()), "net": float(x["net"].sum()),
                     "routes": int(x.groupby(["from", "to"]).ngroups) if len(x) else 0})
    return {"matrix": matrix(), "moves": mv, "occupations": occupations(), "sensitivity": pd.DataFrame(sens),
            "by_route": mv.groupby(["from", "to"])[["people", "net"]].sum().sort_values("people", ascending=False)
            if len(mv) else mv}


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    o = run(demand.plan(400))
    mv = o["moves"]
    print(mv.groupby("year")[["people", "saved", "retraining_cost", "net"]].sum().round(0))
    print(o["by_route"].round(1))
    print(o["sensitivity"].round(0))
    m = o["matrix"]
    print(m.loc[("Customer Service", "junior"), ("Sales", "junior")])
    print(shared_skills(("Customer Service", "junior"), ("Sales", "junior")))
