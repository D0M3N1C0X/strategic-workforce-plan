"""
The workforce plan of one employer, from its own staff list: who leaves, how many people are needed, who can move to
another site or department, who has to be hired and what it costs, three to five years ahead. Plain Python, no table
library. web/plan.js does the same arithmetic in the browser; src/build_tool.py writes cases computed here and
tests/js/check_plan.mjs fails at the first difference.

**Who is still here.** A person leaves for one of four reasons, each with its own date or rate:

- *turnover*: a yearly rate (leavers over average headcount), one for the first year in the job and one after it. The
  chance of being here after t years is e^-(rate x t), counting the first-year rate only until the first anniversary.
  One pair of rates for the whole company is the rule that forecast best in this repository's backtest (supply.py);
  a department can still be given its own rate, and its first-year rate moves in proportion.
- *a fixed-term contract that ends*: leaves on the day, except the share the employer expects to keep.
- *a leaving date already known*.
- *the statutory pension age* of the country (sources.py's table), on the day the person reaches it, moved earlier or
  later by a setting. Someone already past it is counted as retiring in the first year.

**How sure.** The variance of the staff still here is the chance in each person's fate, plus, when the rate was
estimated from n leavers, the rate's own uncertainty (1/n in relative terms). It does not hold a change of climate:
in the backtest one half-year's rate missed the next one's total.

**How many are needed.** Each line of the plan covers the units it names (site, department, level or role); the most
specific line wins, the last one among equals; a unit no line covers keeps today's staff.

**Closing the gap.** Moves first, as the employer decided them, then hires for what is missing, within a yearly
ceiling when there is one. A hire starts half-way through the year on average. People over the need are never
dismissed by the plan: they are shown until turnover absorbs them.
"""
import math
from calendar import monthrange
from datetime import date

Z80 = 1.2815515655446004                 # an 80% range, normal
DAYS = 365.25


def add_months(iso: str, n: int) -> str:
    y, m, d = (int(x) for x in iso.split("-"))
    i = y * 12 + m - 1 + n
    y, m = i // 12, i % 12 + 1
    return f"{y:04d}-{m:02d}-{min(d, monthrange(y, m)[1]):02d}"


def years_between(a: str, b: str) -> float:
    return (date.fromisoformat(b) - date.fromisoformat(a)).days / DAYS


# ---- pension age -------------------------------------------------------------------------------------------------
def pension_months(rules: list[dict], country: str, sex: str, birth_year: int, year: int) -> int | None:
    """The statutory pension age in months for someone who reaches it in a given year. Without the sex, the age for
    men: where the two differ (Poland) it is the later one."""
    best = None
    for r in rules:
        if r["country"] != country or r["sex"] not in ("all", sex or "M"):
            continue
        if r["rule"] == "birth":
            if r["birth_from"] <= birth_year <= r["birth_to"]:
                return r["months"]
        elif best is None or best["from_year"] <= r["from_year"] <= year:
            best = r
    return best["months"] if best else None


def pension_date(p: dict, how: dict) -> str | None:
    if not p.get("birth") or not how["retire"]["on"]:
        return None
    shift = round(how["retire"]["shift"] * 12)
    own = how["retire"]["ages"].get(p["country"])
    by, sy = int(p["birth"][:4]), int(how["snapshot"][:4])
    if own:
        return add_months(p["birth"], round(own * 12) + shift)
    for y in range(sy, sy + 70):
        m = pension_months(how["pension"], p["country"], p.get("sex"), by, y)
        if m is None:
            return None
        d = add_months(p["birth"], m)
        if int(d[:4]) <= y:
            return add_months(p["birth"], m + shift)
    return None


# ---- the past: rates from the employer's own leavers --------------------------------------------------------------
def unplanned(p: dict, how: dict) -> bool:
    """A leaver who counts as turnover: not the end of a fixed-term contract, not a retirement."""
    if p.get("contract_end") and p["exit"] >= p["contract_end"]:
        return False
    d = pension_date(p, how)
    return not (d and p["exit"] >= d)


def rates(people: list[dict], start: str, end: str, how: dict) -> dict:
    """Leavers and person-years between two days, split at the first anniversary."""
    n, t = [0, 0], [0.0, 0.0]
    for p in people:
        a = max(start, p["hire"]) if p.get("hire") else start
        b = min(end, p["exit"]) if p.get("exit") else end
        if b <= a:
            continue
        year1 = add_months(p["hire"], 12) if p.get("hire") else a
        first = max(0.0, years_between(a, min(b, year1))) if year1 > a else 0.0
        t[0] += first
        t[1] += years_between(a, b) - first
        if p.get("exit") and start < p["exit"] <= end and unplanned(p, how):
            n[0 if p["exit"] < year1 else 1] += 1
    total, years = n[0] + n[1], t[0] + t[1]
    every = total / years if years else 0.0
    split = n[0] >= 5 and n[1] >= 5
    return {"leavers": total, "years": years, "all": every,
            "first": n[0] / t[0] if split else every, "late": n[1] / t[1] if split else every, "split": split}


def backtest(people: list[dict], how: dict) -> dict | None:
    """The rule tried on the employer's own past: rates from one stretch, leavers of the next. Twelve months each
    when the file reaches back two years, six otherwise; nothing with fewer than ten leavers in either."""
    snap = how["snapshot"]
    exits = sorted(p["exit"] for p in people if p.get("exit") and p["exit"] <= snap)
    if not exits:
        return None
    w = 12 if exits[0] <= add_months(snap, -23) else 6
    mid, start = add_months(snap, -w), add_months(snap, -2 * w)
    r = rates(people, start, mid, how)
    here = [p for p in people if (not p.get("hire") or p["hire"] <= mid) and (not p.get("exit") or p["exit"] > mid)]
    actual = sum(1 for p in here if p.get("exit") and p["exit"] <= snap and unplanned(p, how))
    if r["leavers"] < 10 or actual < 10:
        return None
    t, left, var, grad = years_between(mid, snap), 0.0, 0.0, 0.0
    for p in here:
        h = cumulative(r["late"], r["first"], first_left(p, mid), t)
        s = math.exp(-h)
        left += 1 - s
        var += s * (1 - s)
        grad += s * h
    sd = math.sqrt(var + grad * grad / r["leavers"])
    return {"months": w, "from": mid, "people": len(here), "expected": left, "low": left - Z80 * sd,
            "high": left + Z80 * sd, "actual": actual}


# ---- supply --------------------------------------------------------------------------------------------------------
def first_left(p: dict, day: str) -> float:
    """Years still to go to the first anniversary in the job."""
    return max(0.0, years_between(day, add_months(p["hire"], 12))) if p.get("hire") else 0.0


def cumulative(late: float, first: float, first_years: float, t: float) -> float:
    return late * t + (first - late) * min(t, first_years)


def dept_rates(how: dict, plan: dict, department: str) -> tuple[float, float]:
    r = how["rates"]
    late = r["by"].get(department, r["late"])
    first = r["first"] * late / r["late"] if r["late"] > 0 else r["first"]
    return late * plan["exit_x"], first * plan["exit_x"]


def key(u: dict) -> tuple:
    return (u["country"], u["site"], u["department"], u["split"])


def units(people: list[dict], extra: list[dict]) -> list[dict]:
    out, pay = {}, {}
    for p in people:
        k = key(p)
        if k not in out:
            out[k] = {"country": k[0], "site": k[1], "department": k[2], "split": k[3], "today": 0}
            pay[k] = []
        out[k]["today"] += 1
        if p.get("cost") is not None:
            pay[k].append(p["cost"])
    given = {}
    for u in extra:
        k = key(u)
        if k not in out:
            out[k] = {"country": k[0], "site": k[1], "department": k[2], "split": k[3], "today": 0}
            pay[k] = []
        if u.get("cost"):
            given[k] = u["cost"]
    cells = [out[k] for k in sorted(out)]
    # a unit with nobody in it costs what its nearest relatives do
    near = [lambda a, b: a[0] == b[0] and a[2:] == b[2:], lambda a, b: a[0] == b[0] and a[2] == b[2],
            lambda a, b: a[0] == b[0], lambda a, b: a[2] == b[2], lambda a, b: True]
    for u in cells:
        k, costs = key(u), pay[key(u)]
        for test in near:
            if costs or k in given:
                break
            costs = [c for j in sorted(pay) if test(k, j) for c in pay[j]]
        u["cost"] = given[k] if k in given and not pay[k] else sum(costs) / len(costs) if costs else 0.0
    return cells


CAUSES = ("turnover", "contract", "known", "retirement")


def supply(people: list[dict], cells: list[dict], how: dict, plan: dict) -> dict:
    n, H = len(cells), how["horizon"]
    at = {key(u): i for i, u in enumerate(cells)}
    ends = [add_months(how["snapshot"], 12 * (k + 1)) for k in range(H)]
    grid = lambda: [[0.0] * n for _ in range(H)]
    here, var, grad = grid(), grid(), grid()
    left = {c: grid() for c in CAUSES}
    for p in people:
        i = at[key(p)]
        late, first = dept_rates(how, plan, p["department"])
        f = first_left(p, how["snapshot"])
        chance = lambda t, late=late, first=first, f=f: math.exp(-cumulative(late, first, f, t))
        pension, known, contract = pension_date(p, how), p.get("exit"), p.get("contract_end")
        stop = min((d for d in (pension, known) if d), default=None)
        if contract and stop and contract >= stop:
            contract = None
        before = 1.0
        for k, end in enumerate(ends):
            s = chance(k + 1.0)
            keep = how["renew"] if contract and contract <= end else 1.0
            s_now = 0.0 if stop and stop <= end else s * keep
            prev = ends[k - 1] if k else ""
            out = 0.0
            if contract and prev < contract <= end:
                x = chance(max(0.0, years_between(how["snapshot"], contract))) * (1 - how["renew"])
                left["contract"][k][i] += x
                out += x
            if stop and prev < stop <= end:
                x = chance(max(0.0, years_between(how["snapshot"], stop))) * keep
                left["known" if stop == known else "retirement"][k][i] += x
                out += x
            left["turnover"][k][i] += before - s_now - out
            here[k][i] += s_now
            var[k][i] += s_now * (1 - s_now)
            grad[k][i] += s_now * cumulative(late, first, f, k + 1.0)
            before = s_now
    return {"here": here, "var": var, "grad": grad, "left": left}


def spread(var: float, grad: float, leavers: int) -> float:
    return Z80 * math.sqrt(var + (grad * grad / leavers if leavers else 0.0))


# ---- demand --------------------------------------------------------------------------------------------------------
def demand(cells: list[dict], rows: list[dict], horizon: int) -> list[list[float]]:
    covers = lambda r, u: all(not r[f] or r[f] == u[f] for f in ("site", "department", "split"))
    weight = lambda r: sum(1 for f in ("site", "department", "split") if r[f])
    owner = []
    for u in cells:
        best = None
        for j, r in enumerate(rows):
            if covers(r, u) and (best is None or weight(r) >= weight(rows[best])):
                best = j
        owner.append(best)
    group = {j: [i for i, o in enumerate(owner) if o == j] for j in range(len(rows))}

    def share(j: int) -> list[float]:
        mine = [cells[i]["today"] for i in group[j]]
        total = sum(mine)
        return [x / total if total else 1 / len(mine) for x in mine]

    out, prev = [], [float(u["today"]) for u in cells]
    for k in range(horizon):
        d = list(prev)
        for j, r in enumerate(rows):
            if r["kind"] == "pct":
                for i in group[j]:
                    d[i] = prev[i] * (1 + r["values"][k])
            elif r["kind"] == "work":
                for i in group[j]:
                    d[i] = prev[i] * (1 + r["volume"]) / (1 + r["output"])
            elif r["kind"] == "heads":
                for i, s in zip(group[j], share(j), strict=True):
                    d[i] = r["values"][k] * s
        rest = sum(d[i] for i, o in enumerate(owner) if o is None or rows[o]["kind"] != "ratio")
        for j, r in enumerate(rows):
            if r["kind"] == "ratio":
                for i, s in zip(group[j], share(j), strict=True):
                    d[i] = rest / r["per"] * s
        out.append(d)
        prev = d
    return out


# ---- the plan ------------------------------------------------------------------------------------------------------
def moved(cells: list[dict], here: list[list[float]], moves: list[dict], how: dict, plan: dict) -> tuple:
    """Staff still here after the moves, and how many people each move finds: never more than are still there."""
    at, after, done = {key(u): i for i, u in enumerate(cells)}, [list(x) for x in here], []
    for m in moves:
        a, b, k = at.get(tuple(m["from"])), at.get(tuple(m["to"])), m["year"] - 1
        if a is None or b is None or a == b or not 0 <= k < how["horizon"]:
            done.append(0.0)
            continue
        late, _ = dept_rates(how, plan, cells[b]["department"])
        n = max(0.0, min(m["people"], *(after[j][a] / math.exp(-late * (j - k)) for j in range(k, how["horizon"]))))
        for j in range(k, how["horizon"]):
            x = n * math.exp(-late * (j - k))
            after[j][a] -= x
            after[j][b] += x
        done.append(n)
    return after, done


def move_cost(a: dict, b: dict, how: dict) -> float:
    c = how["move_cost"]
    way = c["abroad"] if a["country"] != b["country"] else c["site"] if a["site"] != b["site"] else 0.0
    return way + (c["retrain"] if a["department"] != b["department"] or a["split"] != b["split"] else 0.0)


def run(people: list[dict], how: dict, plan: dict) -> dict:
    H, cells = how["horizon"], units(people, plan["units"])
    n, sup = len(cells), supply(people, cells, how, plan)
    need = demand(cells, plan["demand"], H)
    after, done = moved(cells, sup["here"], plan["moves"], how, plan)
    r = [dept_rates(how, plan, u["department"]) for u in cells]
    stay = [[math.exp(-cumulative(late, first, 1.0, j + 0.5)) for j in range(H)] for late, first in r]
    at = {key(u): i for i, u in enumerate(cells)}
    hires, head, years = [], [], []
    for k in range(H):
        h = [max(0.0, (need[k][i] - after[k][i] - sum(hires[j][i] * stay[i][k - j] for j in range(k))) / stay[i][0])
             for i in range(n)]
        wanted = sum(h)
        if plan["max_hires"] and wanted > plan["max_hires"]:
            h = [x * plan["max_hires"] / wanted for x in h]
        hires.append(h)
        hd = [after[k][i] + sum(hires[j][i] * stay[i][k - j] for j in range(k + 1)) for i in range(n)]
        head.append(hd)
        g = (1 + how["raise"]) ** (k + 1)
        now = [(m, x) for m, x in zip(plan["moves"], done, strict=True) if m["year"] == k + 1 and x > 0]
        over = [max(0.0, hd[i] - need[k][i]) for i in range(n)]
        years.append({
            "end": add_months(how["snapshot"], 12 * (k + 1)), "here": sum(sup["here"][k]),
            "range": spread(sum(sup["var"][k]), sum(sup["grad"][k]), how["rates"]["leavers"]),
            **{c: sum(sup["left"][c][k]) for c in CAUSES},
            "need": sum(need[k]), "gap": sum(max(0.0, need[k][i] - sup["here"][k][i]) for i in range(n)),
            "moves": sum(x for _, x in now), "wanted": wanted, "hires": sum(h), "head": sum(hd), "over": sum(over),
            "short": sum(max(0.0, need[k][i] - hd[i]) for i in range(n)),
            "payroll": sum(hd[i] * cells[i]["cost"] for i in range(n)) * g,
            "over_cost": sum(over[i] * cells[i]["cost"] for i in range(n)) * g,
            "recruiting": sum(h[i] * how["cost_per_hire"].get(cells[i]["country"], 0) for i in range(n)),
            "moving": sum(x * move_cost(cells[at[tuple(m["from"])]], cells[at[tuple(m["to"])]], how) for m, x in now),
            "cover": sum(h[i] * how["months"].get(cells[i]["country"], 0) / 12 * cells[i]["cost"]
                         for i in range(n)) * how["cover"] * g})
    return {"units": cells, "supply": sup, "need": need, "after": after, "done": done, "hires": hires, "head": head,
            "years": years}


KINDS = ("site", "retrain", "abroad")


def kind(a: dict, b: dict, split: str) -> str | None:
    """What a move between two units would be, or None when the plan would not suggest it."""
    same = a["department"] == b["department"] and a["split"] == b["split"]
    if same and a["site"] != b["site"]:
        return "site" if a["country"] == b["country"] else "abroad"
    if a["country"] == b["country"] and a["site"] == b["site"]:
        if split == "role":
            return "retrain" if a["department"] == b["department"] else None
        return "retrain" if a["split"] == b["split"] else None
    return None


def suggest(people: list[dict], how: dict, plan: dict, allow: list[str], accept: float, split: str) -> list[dict]:
    """Moves that would last: from a unit over its need in this year and every later one, to a unit under it in the
    same way. Only the share of people expected to accept, in whole people; other sites first, then other
    departments in the same site, then other countries."""
    cells = units(people, plan["units"])
    n, H = len(cells), how["horizon"]
    here = supply(people, cells, how, plan)["here"]
    need = demand(cells, plan["demand"], H)
    after, done = moved(cells, here, plan["moves"], how, plan)
    pairs = [(KINDS.index(w), a, b) for a in range(n) for b in range(n)
             if a != b and (w := kind(cells[a], cells[b], split)) in allow]
    late = [dept_rates(how, plan, u["department"])[0] for u in cells]
    used, out = [0.0] * n, []
    at = {key(u): i for i, u in enumerate(cells)}
    for m, x in zip(plan["moves"], done, strict=True):          # whoever refused was already asked
        if tuple(m["from"]) in at:
            used[at[tuple(m["from"])]] += x
    for k in range(H):
        lasting = lambda i, sign, k=k, now=after: max(0.0, min(
            sign * (now[j][i] - need[j][i]) / math.exp(-late[i] * (j - k)) for j in range(k, H)))
        over = [lasting(i, 1) for i in range(n)]
        over = [max(0.0, accept * (over[i] + used[i]) - used[i]) for i in range(n)]
        under = [lasting(i, -1) for i in range(n)]
        for w, a, b in sorted(pairs, key=lambda x: (x[0], -round(min(over[x[1]], under[x[2]]), 6), x[1], x[2])):
            x = math.floor(min(over[a], under[b]) + 1e-9)
            if x < 1:
                continue
            m = {"from": list(key(cells[a])), "to": list(key(cells[b])), "year": k + 1, "people": x}
            after, done = moved(cells, after, [m], how, plan)
            over[a] -= done[0]
            under[b] -= done[0]
            used[a] += done[0]
            out.append({**m, "kind": KINDS[w]})
    return out
