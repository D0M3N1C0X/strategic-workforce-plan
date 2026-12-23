"""
Writes what the workforce plan tool needs (web/tool.json, the sample company, the template) and the cases its
JavaScript is checked on (tests/fixtures/plan_vectors.json), computed by company_plan.py. The rules that price a person
and read a staff file are workforce-cost-model's own files, copied unchanged into web/budget at a pinned commit.
"""
import hashlib
import json
import random
from datetime import date, timedelta

import pandas as pd

import company_plan as P
import config as C
import sources

WEB = C.ROOT / "web"
VECTORS = C.ROOT / "tests" / "fixtures" / "plan_vectors.json"
# Illustrative, and said to be so on the page: what an employer replaces with its own figures.
CLIENT = {"turnover": 0.10, "accept": 0.5, "renew": 0.0, "months": 2.0, "cover": 0.0, "raise": 0.0,
          "move_cost": {"site": 5000, "abroad": 12000, "retrain": 3000}}
SAMPLE_COLUMNS = {"employee_id": "employee_id", "site": "site", "country": "country", "department": "department",
                  "job_level": "level", "hire_date": "hire_date", "exit_date": "exit_date", "age": "age",
                  "gender": "gender", "fte": "fte", "base_salary_eur": "base_salary"}


def verify() -> None:
    for path, digest in C.BUDGET_FILES.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{path} does not match the pinned checksum; copy it again from {C.WCM_REPO} at "
                             f"{C.BUDGET_COMMIT}")


def pension() -> list[dict]:
    out = []
    for r in sources.rules():
        x = {"country": r["country"], "sex": r["sex"], "rule": r["rule"],
             "months": int(r["age_years"]) * 12 + int(r["age_months"])}
        x |= ({"birth_from": int(r["birth_from"]), "birth_to": int(r["birth_to"])} if r["rule"] == "birth"
              else {"from_year": int(r["from_year"])})
        out.append(x)
    return out


def line(kind: str, site: str = "", department: str = "", **rest) -> dict:
    return {"site": site, "department": department, "split": "", "kind": kind, **rest}


def sample(e: dict, inp: dict) -> dict:
    """The sample company's own plan: demand by department as in this repository's report, HR in proportion to the
    rest; and a second one that moves Munich's customer service to Barcelona in three years."""
    by = [{d: sum(x for x, c in zip(row, inp["cells"], strict=True) if c["department"] == d) for d in C.DEPARTMENTS}
          for row in [[c["today"] for c in inp["cells"]], *e["demand"]]]
    today = {(c["site"], c["department"]): 0 for c in ({"site": C.SITES[x["country"]], **x} for x in inp["cells"])}
    for c in inp["cells"]:
        today[(C.SITES[c["country"]], c["department"])] += c["today"]
    rows = [line("ratio", department=d, per=round(1 / inp["hr_ratio"], 1)) if d == C.RATIO_DEPARTMENT else
            line("pct", department=d, values=[round(by[k + 1][d] / by[k][d] - 1, 3) for k in range(3)])
            for d in C.DEPARTMENTS]
    de, es = today[("Munich", "Customer Service")], today[("Barcelona", "Customer Service")]
    steps = [0.6, 0.25, 0.0]
    hub = [*rows, line("heads", "Munich", "Customer Service", values=[round(de * s) for s in steps]),
           line("heads", "Barcelona", "Customer Service", values=[round(es + de * (1 - s) * 0.9) for s in steps])]
    hm = sources.hire_months().groupby("country")["months"].mean()
    return {"snapshot": C.SNAPSHOT.isoformat(), "months": {c: round(float(hm[c]), 1) for c in C.COUNTRIES},
            "demand": rows, "hub": hub,
            "moves": [{"from": ["DE", "Munich", "Customer Service", ""], "to": ["ES", "Barcelona", "Customer Service", ""],
                       "year": 1, "people": 20}]}


def write_inputs(e: dict, inp: dict) -> dict:
    tool = {"pension": pension(), "client": CLIENT, "sample": sample(e, inp)}
    (WEB / "tool.json").write_text(json.dumps(tool, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    staff = pd.read_csv(C.SOURCE_EMPLOYEES, keep_default_na=False, dtype=str)
    staff["site"] = staff["country"].map(C.SITES)
    staff[list(SAMPLE_COLUMNS)].rename(columns=SAMPLE_COLUMNS).to_csv(WEB / "sample_staff.csv", index=False,
                                                                     lineterminator="\n")
    pd.DataFrame([["E001", "Milan", "IT", "Sales", "Account manager", "L3", "2019-03-01", "", "", "1971-05-20", "F", 1.0,
                   42000],
                  ["E002", "Bologna", "IT", "Operations", "Warehouse operator", "L2", "2025-09-15", "2027-06-30", "",
                   "1998-11-02", "M", 0.8, 29500],
                  ["E003", "Milan", "IT", "Sales", "Account manager", "L3", "2021-11-02", "", "2026-04-30", "1989-01-14",
                   "M", 1.0, 39000]],
                 columns=["employee_id", "site", "country", "department", "role", "level", "hire_date", "contract_end",
                          "exit_date", "birth_date", "gender", "fte", "base_salary"]).to_csv(
        WEB / "template_staff.csv", index=False, lineterminator="\n")
    return tool


def sample_people() -> list[dict]:
    """The sample file as the page reads it, by department and site, without pay."""
    s = pd.read_csv(WEB / "sample_staff.csv", keep_default_na=False)
    snap = C.SNAPSHOT.isoformat()
    # age in whole years: born in the middle of the year that ends at the snapshot
    return [{"country": r.country, "site": r.site, "department": r.department, "split": "", "hire": r.hire_date,
             "exit": r.exit_date or None, "contract_end": None, "sex": r.gender,
             "birth": P.add_months(snap, -(int(r.age) * 12 + 6)), "cost": None} for r in s.itertuples()]


def base_how(tool: dict) -> dict:
    return {"snapshot": C.SNAPSHOT.isoformat(), "horizon": 3, "pension": tool["pension"],
            "retire": {"on": True, "shift": 0, "ages": {}}, "renew": 0.0, "raise": 0.0, "cover": 0.0,
            "cost_per_hire": {"IT": 4000, "PL": 2500, "DE": 5000, "ES": 3000}, "months": tool["sample"]["months"],
            "move_cost": CLIENT["move_cost"], "rates": {"late": 0.1, "first": 0.2, "by": {}, "leavers": 0}}


def with_rates(people: list[dict], how: dict) -> dict:
    r = P.rates(people, P.add_months(how["snapshot"], -12), how["snapshot"], how)
    return {**how, "rates": {"late": r["late"], "first": r["first"], "by": {}, "leavers": r["leavers"]}}


def case(name: str, people: list[dict], how: dict, plan: dict, split: str, accept: float, people_in: bool = True) -> dict:
    now = [p for p in people if not (p.get("exit") and p["exit"] <= how["snapshot"])]
    ideas = P.suggest(now, how, plan, ["site", "retrain", "abroad"], accept, split)
    full = P.run(now, how, {**plan, "moves": [*plan["moves"], *ideas]})
    r = P.run(now, how, plan)
    out = {"name": name, "how": how, "plan": plan, "split": split, "accept": accept, "suggest": ideas,
           "rates": P.rates(people, P.add_months(how["snapshot"], -12), how["snapshot"], how),
           "backtest": P.backtest(people, how), "years": r["years"], "with_moves": full["years"], "need": r["need"],
           "head": r["head"], "done": r["done"], "costs": [u["cost"] for u in r["units"]]}
    return {**out, "people": people} if people_in else out


def invented(k: int, tool: dict) -> dict:
    """An invented employer: a few sites, uneven units, odd dates, a plan with every kind of line."""
    g = random.Random(4100 + k)
    snap, H = f"{g.choice([2026, 2027, 2028])}-{g.choice(['02-28', '06-30', '12-31'])}", g.choice([3, 4, 5])
    sites = g.sample([("IT", "Milano"), ("IT", "Bari"), ("PL", "Łódź"), ("DE", "Köln"), ("ES", "Sevilla"),
                      ("FR", "Lyon")], g.randint(2, 4))
    depts, splits = ["Sales", "Ops", "IT"], g.choice([[""], ["A", "B"]])
    day = lambda back, ahead: (date.fromisoformat(snap) + timedelta(days=g.randint(-back, ahead))).isoformat()
    people = []
    for _ in range(g.choice([12, 60, 260])):
        c, s = g.choice(sites)
        hire = day(6000, 0) if g.random() < 0.9 else None
        out = day(800, 0) if g.random() < 0.3 else day(-1, 700) if g.random() < 0.03 else None
        if out and hire and out <= hire:
            out = None
        people.append({"country": c, "site": s, "department": g.choice(depts), "split": g.choice(splits), "hire": hire,
                       "exit": out, "contract_end": day(-1, 1200) if g.random() < 0.15 else None,
                       "birth": f"{g.randint(1958, 2003)}-{g.randint(1, 12):02d}-{g.randint(1, 28):02d}"
                       if g.random() < 0.9 else None, "sex": g.choice(["F", "M", ""]),
                       "cost": round(g.uniform(25000, 90000), 2) if g.random() < 0.95 else None})
    late = round(g.uniform(0, 0.08 if k % 2 else 0.25), 3)
    how = {**base_how(tool), "snapshot": snap, "horizon": H, "renew": g.choice([0.0, 0.4]),
           "raise": g.choice([0.0, 0.02]), "cover": g.choice([0.0, 1.4]),
           "retire": {"on": g.random() < 0.85, "shift": g.choice([-1.5, 0, 0, 2]), "ages": g.choice([{}, {"FR": 64}])},
           "rates": {"late": late, "first": round(late * g.uniform(1, 3), 3),
                     "by": g.choice([{}, {"Sales": round(g.uniform(0, 0.3), 3)}]), "leavers": g.choice([0, 14, 90])}}
    pct = lambda lo, hi: [round(g.uniform(lo, hi), 3) for _ in range(H)]
    rows = [line("pct", department="Sales", values=pct(-0.4, 0.3)),
            line("work", department="Ops", volume=round(g.uniform(-0.1, 0.2), 3), output=round(g.uniform(0, 0.1), 3)),
            line("heads", sites[0][1], "Sales", values=[g.randint(0, 60) for _ in range(H)]),
            line("ratio", department="IT", per=g.choice([4, 9.5]))]
    rows = g.sample(rows, g.randint(0, 4))
    new = [{"country": "PL", "site": "Gdynia", "department": "Ops", "split": splits[0], "cost": g.choice([None, 31000.0])}]
    if new and g.random() < 0.5:
        rows.append(line("heads", "Gdynia", values=[g.randint(1, 25) for _ in range(H)]))
    else:
        new = []
    units = P.units([p for p in people if not (p["exit"] and p["exit"] <= snap)], new)
    moves = [{"from": list(P.key(g.choice(units))), "to": list(P.key(g.choice(units))), "year": g.randint(1, H),
              "people": g.choice([1, 3, 40])} for _ in range(g.randint(0, 3))]
    plan = {"units": new, "demand": rows, "moves": moves, "exit_x": g.choice([1.0, 0.8, 1.3]),
            "max_hires": g.choice([0, 0, 5])}
    return case(f"invented {k}", people, how, plan, "level" if splits != [""] else "", g.choice([1.0, 0.5]))


def write_vectors(tool: dict) -> int:
    people = sample_people()
    how = with_rates(people, base_how(tool))
    plain = {"units": [], "moves": [], "exit_x": 1.0, "max_hires": 0}
    cases = [case("sample", people, how, {**plain, "demand": tool["sample"]["demand"]}, "", CLIENT["accept"], False),
             case("sample, hub", people, how, {**plain, "demand": tool["sample"]["hub"]}, "", CLIENT["accept"], False),
             *(invented(k, tool) for k in range(24))]
    VECTORS.write_text(json.dumps({"cases": cases}, ensure_ascii=False) + "\n", encoding="utf-8")
    return len(cases)


def main(e: dict, inp: dict) -> None:
    verify()
    tool = write_inputs(e, inp)
    print(f"plan tool -> web/tool.json, web/sample_staff.csv; {write_vectors(tool)} cases for the JavaScript check")
