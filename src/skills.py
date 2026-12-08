"""
Skills and internal mobility: which gaps the employer can fill from inside, and what that saves.

Each department and seniority band (L1-L3 junior, L4-L6 senior) is mapped to an occupation of ESCO, the EU's
classification of skills and occupations, with its essential and optional skills as ESCO v1.2.0 lists them
(esco_data.py: job-search-agent's packed ESCO). Two roles are close when they share skills: a weighted Jaccard
index, optional skills counting OPTIONAL_WEIGHT of an essential one.

The plan (demand.py) leaves some cells with staff over demand and others hiring. A person can move from the first to
the second when the two roles share at least MOVE_THRESHOLD of their skills, in the same country and at the same
level. Each move avoids a hire (its recruiting cost and the contractor while the vacancy is open) and a year of
overstaffing in the cell left behind, and costs the months of retraining: MAX_RETRAIN_MONTHS for a person who has
none of the new role's essential skills, in proportion to the share of them the old role lacks.

Two more readings of the same data: for each move, the essential skills to train (reskilling); for each role the
plan hires, the ESCO occupations outside the organisation whose skills are closest, named in the country's language
(talent pools): where to recruit or retrain from when the market is tight.
"""
import pandas as pd

import config as C
import demand
import esco_data as E
import sources
import titles
import wcm


def band(level: str) -> str:
    return "junior" if C.LEVELS.index(level) < 3 else "senior"


def occupations() -> pd.DataFrame:
    return pd.read_csv(C.ESCO_OCC_FILE)


def position(role: tuple) -> int:
    """The ESCO occupation a (department, band) role is mapped to, as a position in the packed data."""
    return E.occupation(C.ESCO_OCCUPATIONS[role])


def weights() -> dict[str, dict[int, float]]:
    return {E.uri(position(k)): E.weights(position(k)) for k in C.ESCO_OCCUPATIONS}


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
    shared = set(E.weights(position(a))) & set(E.weights(position(b)))
    return sorted(E.skill_name(s) for s in shared)[:n]


def missing(a: tuple, b: tuple) -> list[int]:
    """The essential skills of role b that role a does not list at all, essential or optional."""
    have = set(E.weights(position(a)))
    return [s for s in E.essential(position(b)) if s not in have]


def retrain_months(a: tuple, b: tuple) -> float:
    need = E.essential(position(b))
    return C.MAX_RETRAIN_MONTHS * len(missing(a, b)) / len(need) if need else 0.0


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
                    retrain = retrain_months((a, b), (t, b))
                    saved = n * (wcm.CONFIG.COST_PER_HIRE[c]
                                 + hm[(c, t)] / 12 * cph[(c, t, lv)] * C.CONTRACTOR_PREMIUM
                                 + cph[(c, a, lv)])
                    cost = n * retrain / 12 * cph[(c, a, lv)]
                    rows.append({"year": y, "country": c, "level": lv, "from": a, "to": t, "similarity": sim,
                                 "people": n, "retrain_months": retrain, "saved": saved, "retraining_cost": cost,
                                 "net": saved - cost})
    return pd.DataFrame(rows, columns=["year", "country", "level", "from", "to", "similarity", "people",
                                       "retrain_months", "saved", "retraining_cost", "net"])


def reskilling(routes: list[tuple], lang: str = "en") -> pd.DataFrame:
    """For each (from, to, band) route, the new role's essential skills the old one lacks."""
    rows = []
    for a, t, b in routes:
        gap = missing((a, b), (t, b))
        rows.append({"from": a, "to": t, "band": b, "similarity": matrix().loc[(a, b), (t, b)],
                     "essential": len(E.essential(position((t, b)))), "to_train": len(gap),
                     "retrain_months": retrain_months((a, b), (t, b)),
                     "skills": "; ".join(sorted(E.skill_name(s, lang) for s in gap))})
    return pd.DataFrame(rows)


def pools(role: tuple, n: int = C.POOL_SIZE, lang: str = "en") -> pd.DataFrame:
    """The ESCO occupations closest to a role by skills, the mapped roles themselves and their own narrower or broader
    occupations left out: who else does work like this."""
    target = position(role)
    w = E.weights(target)
    mapped = {position(k) for k in C.ESCO_OCCUPATIONS}
    scored = []
    for occ in range(len(E.esco().occupations)):
        if occ in mapped or E.proximity(occ, target) >= 0.9:
            continue
        sim = similarity(w, E.weights(occ))
        if sim > 0:
            scored.append((-sim, E.code(occ), occ))
    return pd.DataFrame([{"department": role[0], "band": role[1], "rank": i + 1, "occupation": E.name(occ, lang),
                          "english": E.name(occ), "code": E.code(occ), "similarity": -neg}
                         for i, (neg, _, occ) in enumerate(sorted(scored)[:n])])


def talent_pools(d: dict, n_cells: int = C.POOL_CELLS) -> pd.DataFrame:
    """The cells the plan finds hardest to fill (hires in FY2027 times months to fill a post), each with its closest
    outside occupations named in the country's language."""
    hm = sources.hire_months().set_index(["country", "department"])["months"]
    h = d["hires"][C.YEARS[0]].groupby(level=[0, 1]).sum()
    b = d["hires"][C.YEARS[0]].rename(lambda lv: band(lv), level=2).groupby(level=[0, 1, 2]).sum()
    cells = sorted(((h[(c, dep)] * hm[(c, dep)], c, dep) for c, dep in h.index if h[(c, dep)] > 0), reverse=True)
    rows = []
    for load, c, dep in cells[:n_cells]:
        bd = max(("junior", "senior"), key=lambda x: b.get((c, dep, x), 0.0))
        p = pools((dep, bd), lang=C.COUNTRY_LANGUAGE[c])
        rows += [{"country": c, "hires": float(h[(c, dep)]), "months_to_fill": float(hm[(c, dep)]),
                  "vacancy_months": float(load), **r} for r in p.to_dict("records")]
    return pd.DataFrame(rows)


THRESHOLDS = (0.05, 0.075, 0.10, 0.125, 0.15)


def run(d: dict | None = None) -> dict:
    d = demand.plan() if d is None else d
    mv = moves(d)
    sens = []
    for t in THRESHOLDS:
        x = moves(d, t)
        sens.append({"threshold": t, "people": float(x["people"].sum()), "net": float(x["net"].sum()),
                     "routes": int(x.groupby(["from", "to"]).ngroups) if len(x) else 0})
    low = moves(d, min(THRESHOLDS))      # the routes open at the lowest threshold the report tests
    routes = sorted(set(zip(low["from"], low["to"], low["level"].map(band), strict=True))) if len(low) else []
    return {"matrix": matrix(), "moves": mv, "occupations": occupations(), "sensitivity": pd.DataFrame(sens),
            "reskilling": reskilling(routes), "pools": talent_pools(d), "titles": titles.organisation(),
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
