"""Leadership bench: the readiness rule, the top-down fill and the accounting of vacancies."""
import numpy as np
import pandas as pd

import bench
import config as C


def unit(posts, levels):
    return {"posts": posts, "levels": levels}


def group(ready, n, pe=0.0):
    return {"ready": ready, "n": n, "pe": [pe] * len(C.YEARS), "women": 0}


def test_ready_year_rule():
    p = pd.DataFrame({"performance_rating": [5, 4, 4, 3, 5], "months_since_promotion": [30, 12, 0, 40, 30],
                      "level": ["L3", "L4", "L5", "L4", "L6"]})
    assert bench.ready_year(p, "strict").tolist() == [0, 1, 2, -1, -1]
    assert bench.ready_year(p, "loose").tolist() == [0, 1, 2, 0, -1]


def test_vacancies_are_filled_internally_or_bought():
    # no exits: growth of two L6 posts, one ready L5 now; the L5 it leaves is filled by a ready L4
    u = unit({"L4": [5, 5, 5], "L5": [3, 3, 3], "L6": [3, 3, 3]},
             {"L3": [group(-1, 5)], "L4": [group(-1, 4), group(0, 1)], "L5": [group(-1, 2), group(0, 1)],
              "L6": [group(-1, 1)]})
    o = bench.simulate_unit(u, [0.0] * 3, 0.0, 5, np.random.default_rng(0))
    assert o["L6"]["vacancies"].tolist() == [2] * 5
    assert o["L6"]["internal"].tolist() == [1] * 5 and o["L6"]["external"].tolist() == [1] * 5
    assert o["L5"]["internal"].tolist() == [1] * 5 and o["L5"]["external"].tolist() == [0] * 5
    assert o["L4"]["external"].tolist() == [1] * 5            # nobody ready at L3
    for L in bench.MANAGEMENT:
        assert (o[L]["internal"] + o[L]["external"] == o[L]["vacancies"]).all()


def test_a_ready_later_successor_waits_for_their_year():
    u = unit({"L4": [0, 0, 0], "L5": [0, 0, 0], "L6": [1, 1, 1]},
             {"L3": [], "L4": [], "L5": [group(1, 1)], "L6": []})
    o = bench.simulate_unit(u, [0.0] * 3, 0.0, 3, np.random.default_rng(0))
    assert o["L6"]["external"].tolist() == [1] * 3            # the post opens in year one, the L5 is ready in year two


def test_extra_ready_successors_come_from_people_already_there():
    u = unit({"L4": [0, 0, 0], "L5": [2, 2, 2], "L6": [2, 2, 2]},
             {"L3": [], "L4": [], "L5": [group(-1, 2)], "L6": [group(-1, 1)]})
    base = bench.simulate_unit(u, [0.0] * 3, 0.0, 3, np.random.default_rng(0))
    more = bench.simulate_unit(u, [0.0] * 3, 0.0, 3, np.random.default_rng(0), {"L5": 1})
    assert base["L6"]["internal"].sum() == 0 and more["L6"]["internal"].tolist() == [1] * 3


def test_report_files_agree():
    b = pd.read_csv(C.REPORTS / "bench.csv")
    for rule, g in b.groupby("readiness"):
        assert np.allclose(g["internal"] + g["external"], g["vacancies"], atol=1e-3), rule
    strict = b[b["readiness"] == "strict"]
    share = strict["internal"].sum() / strict["vacancies"].sum()
    readme = (C.ROOT / "README.md").read_text(encoding="utf-8")
    assert f"{share * 100:.0f}% of the next" in readme
    assert f"three years' {strict['vacancies'].sum():.0f} management vacancies" in readme
    loose = b[b["readiness"] == "loose"]
    assert f"{loose['internal'].sum() / loose['vacancies'].sum() * 100:.0f}% if a" in readme
    t = pd.read_csv(C.REPORTS / "bench_targets.csv")
    risky = t[t["risk_now"] >= bench.BENCH_RISK]
    assert f"{(t['ready_now'] == 0).sum()} of {len(t)} units have no L5 ready today" in readme
    assert f"developing {risky['extra_ready_needed'].fillna(0).sum():.0f} L5s" in readme
    plan = (C.REPORTS / "plan.md").read_text(encoding="utf-8")
    assert "## 7. Leadership bench" in plan
