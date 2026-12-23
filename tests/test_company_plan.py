"""The company's own plan (src/company_plan.py), against figures worked out by hand and against rules that must always
hold: nobody disappears, nobody is counted twice, a move never finds more people than there are."""
import math

import pytest

import build_tool
import company_plan as P

SNAP = "2026-12-31"
RULES = build_tool.pension()


def how(**rest):
    return {"snapshot": SNAP, "horizon": 3, "pension": RULES, "retire": {"on": True, "shift": 0, "ages": {}},
            "renew": 0.0, "raise": 0.0, "cover": 0.0, "cost_per_hire": {"IT": 1000}, "months": {"IT": 3.0},
            "move_cost": {"site": 5000, "abroad": 12000, "retrain": 3000},
            "rates": {"late": 0.0, "first": 0.0, "by": {}, "leavers": 0}, **rest}


def rate(late, first=None, by=None, leavers=0):
    return {"late": late, "first": late if first is None else first, "by": by or {}, "leavers": leavers}


def person(site="Milan", department="Sales", country="IT", **rest):
    return {"country": country, "site": site, "department": department, "split": "", "hire": "2015-01-01", "exit": None,
            "contract_end": None, "birth": None, "sex": "", "cost": 40000.0, **rest}


def plan(**rest):
    return {"units": [], "moves": [], "demand": [], "exit_x": 1.0, "max_hires": 0, **rest}


def line(kind, site="", department="", **rest):
    return {"site": site, "department": department, "split": "", "kind": kind, **rest}


def test_turnover_follows_the_rate_and_the_first_year():
    r = P.run([person(), person(hire="2026-07-01")], how(rates=rate(0.1, 0.4)), plan())
    half = P.years_between(SNAP, "2027-07-01")
    assert r["supply"]["here"][0][0] == pytest.approx(math.exp(-0.1) + math.exp(-(0.4 * half + 0.1 * (1 - half))))
    assert r["years"][2]["turnover"] == pytest.approx(r["years"][1]["here"] - r["years"][2]["here"])


def test_contracts_known_exits_and_pensions_leave_on_their_day():
    people = [person(contract_end="2027-06-30"), person(exit="2028-03-31"), person(birth="1961-05-10"), person()]
    r = P.run(people, how(), plan())
    y = r["years"]
    assert [x["here"] for x in y] == pytest.approx([3, 1, 1])
    assert (y[0]["contract"], y[1]["known"], y[1]["retirement"]) == pytest.approx((1, 1, 1))
    kept = P.run(people[:1], how(renew=0.4), plan())["years"][0]
    assert (kept["here"], kept["contract"]) == pytest.approx((0.4, 0.6))


def test_statutory_ages():
    """Italy 67 years until 2026, 67 and 1 month in 2027, 67 and 3 months from 2028; Poland 60 and 65; Germany by
    year of birth."""
    when = lambda birth, country="IT", sex="": P.pension_date(person(country=country, birth=birth, sex=sex), how())
    assert when("1960-01-15") == "2027-02-15"
    assert when("1961-05-10") == "2028-08-10"
    assert when("1967-03-01", "PL", "F") == "2027-03-01"
    assert when("1967-03-01", "PL", "M") == when("1967-03-01", "PL") == "2032-03-01"
    assert when("1964-02-01", "DE") == "2031-02-01"
    assert when("1964-02-01", "FR") is None
    own = how(retire={"on": True, "shift": -1, "ages": {"FR": 64}})
    assert P.pension_date(person(country="FR", birth="1964-02-01"), own) == "2027-02-01"
    assert P.pension_date(person(birth="1961-05-10"), how(retire={"on": False, "shift": 0, "ages": {}})) is None


def test_the_most_precise_line_wins():
    cells = P.units([person()] * 10 + [person("Rome")] * 20 + [person("Rome", "HR")] * 3, [])
    need = P.demand(cells, [line("pct", department="Sales", values=[0.1, 0, 0]),
                            line("heads", "Rome", "Sales", values=[15, 10, 5]),
                            line("ratio", department="HR", per=4)], 3)
    at = {(u["site"], u["department"]): i for i, u in enumerate(cells)}
    assert [need[k][at["Milan", "Sales"]] for k in range(3)] == pytest.approx([11, 11, 11])
    assert [need[k][at["Rome", "Sales"]] for k in range(3)] == [15, 10, 5]
    assert [need[k][at["Rome", "HR"]] for k in range(3)] == pytest.approx([26 / 4, 21 / 4, 16 / 4])


def test_work_and_output():
    cells = P.units([person()] * 100, [])
    assert P.demand(cells, [line("work", volume=0.1, output=0.05)], 2)[1][0] == pytest.approx(100 * (1.1 / 1.05) ** 2)


def test_hires_replace_leavers_and_the_hired_who_leave():
    r = P.run([person()] * 100, how(rates=rate(0.1, 0.3)), plan())
    y1, y2 = r["years"][:2]
    assert y1["hires"] == pytest.approx((100 - 100 * math.exp(-0.1)) / math.exp(-0.15))
    first = y1["hires"] * math.exp(-0.3 - 0.05)          # a full first year, then half a year at the later rate
    assert y2["hires"] == pytest.approx((100 - 100 * math.exp(-0.2) - first) / math.exp(-0.15))
    assert [y["head"] for y in r["years"]] == pytest.approx([100, 100, 100])
    assert y1["recruiting"] == pytest.approx(1000 * y1["hires"])
    assert y1["payroll"] == pytest.approx(100 * 40000)


def test_the_yearly_ceiling_leaves_posts_empty():
    r = P.run([person()] * 10, how(), plan(demand=[line("heads", values=[20, 20, 20])], max_hires=4))
    assert [y["hires"] for y in r["years"]] == pytest.approx([4, 4, 2])
    assert [y["short"] for y in r["years"]] == pytest.approx([6, 2, 0])


def test_nobody_is_dismissed():
    r = P.run([person()] * 10, how(), plan(demand=[line("heads", values=[7, 7, 7])]))
    assert r["years"][-1]["head"] == pytest.approx(10)
    assert r["years"][-1]["over"] == pytest.approx(3)
    assert r["years"][-1]["over_cost"] == pytest.approx(3 * 40000)


def two_sites(**rest):
    return plan(demand=[line("heads", "Milan", values=[6, 6, 6]), line("heads", "Rome", values=[14, 14, 14])], **rest)


def test_a_move_closes_both_gaps_and_is_paid_once():
    people = [person()] * 10 + [person("Rome")] * 10
    move = {"from": ["IT", "Milan", "Sales", ""], "to": ["IT", "Rome", "Sales", ""], "year": 1, "people": 4}
    before, after = (P.run(people, how(), two_sites(moves=m))["years"] for m in ([], [move]))
    assert (sum(y["hires"] for y in before), before[-1]["over"]) == pytest.approx((4, 4))
    assert (sum(y["hires"] for y in after), after[-1]["over"]) == pytest.approx((0, 0))
    assert sum(y["moving"] for y in after) == 4 * 5000


def test_a_move_finds_only_the_people_still_there():
    move = {"from": ["IT", "Milan", "Sales", ""], "to": ["IT", "Rome", "Sales", ""], "year": 1, "people": 50}
    people = [person(contract_end="2028-06-30")] * 6 + [person()] * 4 + [person("Rome")] * 10
    r = P.run(people, how(), plan(moves=[move]))
    assert r["done"] == pytest.approx([4])
    assert min(min(x) for x in r["after"]) >= -1e-9


def test_suggestions_ask_for_the_share_that_accepts_and_do_not_ask_twice():
    people, both = [person()] * 10 + [person("Rome")] * 10, ["site", "retrain", "abroad"]
    first = P.suggest(people, how(), two_sites(), both, 0.5, "")
    assert [(m["people"], m["kind"], m["year"]) for m in first] == [(2, "site", 1)]
    assert P.suggest(people, how(), two_sites(moves=first), both, 0.5, "") == []
    assert P.suggest(people, how(), two_sites(), ["retrain"], 1.0, "") == []


def test_no_move_out_of_a_place_that_will_need_the_people_back():
    p = plan(demand=[line("heads", "Milan", values=[6, 10, 10]), line("heads", "Rome", values=[14, 14, 14])])
    assert P.suggest([person()] * 10 + [person("Rome")] * 10, how(), p, ["site"], 1.0, "") == []


def test_rates_from_the_file_leave_out_contracts_and_pensions():
    here = [person()] * 90
    gone = [person(exit="2026-07-01")] * 10
    planned = [person(exit="2026-06-30", contract_end="2026-06-30"), person(exit="2026-09-01", birth="1959-01-01")]
    r = P.rates([*here, *gone, *planned], "2025-12-31", SNAP, how())
    years = 90 * P.years_between("2025-12-31", SNAP) + 10 * P.years_between("2025-12-31", "2026-07-01")
    years += P.years_between("2025-12-31", "2026-06-30") + P.years_between("2025-12-31", "2026-09-01")
    assert r["leavers"] == 10
    assert r["all"] == pytest.approx(10 / years)
    assert not r["split"]


def test_the_backtest_uses_only_what_was_known():
    """Twenty leavers a year for two years: the first year's rate must forecast about twenty for the second."""
    people = [person()] * 160 + [person(exit=f"2025-{m:02d}-15") for m in range(1, 11)] * 2 \
        + [person(exit=f"2026-{m:02d}-15") for m in range(1, 11)] * 2
    b = P.backtest(people, how())
    assert (b["months"], b["people"], b["actual"]) == (12, 180, 20)
    assert b["low"] < 20 < b["high"]
    changed = [{**p, "exit": None} if (p["exit"] or "") > "2026-06" else p for p in people]
    assert P.backtest(changed, how())["expected"] == pytest.approx(b["expected"])
    assert P.backtest(people[:160], how()) is None


def test_nobody_disappears_in_any_case():
    tool = {"pension": RULES, "sample": {"months": {}}}
    for k in range(8):
        c = build_tool.invented(k, tool)
        r = P.run([p for p in c["people"] if not (p.get("exit") and p["exit"] <= c["how"]["snapshot"])],
                  c["how"], c["plan"])
        before = sum(u["today"] for u in r["units"])
        for y in r["years"]:
            assert before - sum(y[x] for x in P.CAUSES) == pytest.approx(y["here"])
            assert y["head"] - y["need"] == pytest.approx(y["over"] - y["short"])
            before = y["here"]
        for after, here in zip(r["after"], r["supply"]["here"], strict=True):
            assert min(after) >= -1e-9
            assert sum(after) <= sum(here) + 1e-6 or c["plan"]["moves"]
