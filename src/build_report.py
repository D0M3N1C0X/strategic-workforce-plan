"""
The plan as a report: reports/plan.md, rebuilt from the model on every run. Each figure in it is computed here, so
the text cannot drift from the numbers.
"""

import config as C
import supply


def num(x: float, d: int = 0) -> str:
    return f"{x:,.{d}f}"


def pct(x: float, d: int = 1) -> str:
    return f"{x * 100:.{d}f}%"


def table(head: list[str], rows: list[list], align: str) -> str:
    al = {"l": "---", "r": "---:"}
    out = ["| " + " | ".join(head) + " |", "|" + "|".join(al[a] for a in align) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


OWN = "Each cell's own rate"


def write(b: dict, p: dict) -> None:
    s = p["supply"]
    tot = s[s["country"] == "All"].set_index("year")
    today = len(p["today"])
    m = b["methods"]
    best = min(m, key=lambda k: m[k]["wape"])
    L = []
    add = L.append
    add("# Strategic workforce plan, FY2027-FY2029")
    add("")
    add(f"**Employer:** the {num(4000)}-person organisation of [hr-people-analytics]({C.SOURCE_REPO}) in Milan, "
        "Kraków, Munich and Barcelona, the same people as in workforce-cost-model and pay-transparency-readiness-kit.")
    add(f"**Snapshot:** {today:,} people employed on {C.SNAPSHOT:%-d %B %Y}; history: the twelve months before.")
    add("**Data:** synthetic, from the source file at a pinned checksum. Not advice.")
    add("")
    add("## In brief")
    add("")
    add(f"- **Of today's {today:,} people, about {num(tot.loc['FY2029', 'supply'])} will still be here in June 2029** "
        f"(80% range {num(tot.loc['FY2029', 'low'])} to {num(tot.loc['FY2029', 'high'])}), before any hiring: "
        f"{num(tot.loc['FY2027', 'supply'])} after one year, {num(tot.loc['FY2028', 'supply'])} after two.")
    add(f"- **The simplest rule forecasts best.** Tested on the second half of FY2026 with rates from the first half, "
        f"one exit rate for everyone, raised for people in their first months, misses by {pct(m[supply.CHOSEN]['wape'])} "
        f"cell by cell; each cell's own rate misses by {pct(m[OWN]['wape'])}. "
        "A year of history is too little to tell a cell's rate from its noise.")
    add(f"- **The range holds for cells, not for the total.** {pct(b['coverage'], 0)} of cells with ten people or "
        f"more fell inside their 80% range; the company total did not ({b['methods'][supply.CHOSEN]['total_actual']:,} "
        f"against {num(b['total_interval'][0])}-{num(b['total_interval'][1])}): more people left in January-June "
        "than the first half's rate implies, and a range built on one half-year cannot see that.")
    add("")
    add("## 1. Supply: who of today's staff is still here")
    add("")
    add("Each person sits in a cell (country, department, level). Each year they leave, are promoted one level in "
        "the same department, or stay. Hires are not supply: they are the answer to the gap.")
    add("")
    add("**Which rule.** Each candidate is estimated on July-December 2025 only, then projects the staff of 31 "
        "December 2025 to 30 June 2026 and is scored against where those people actually were. The error is the sum "
        "of absolute misses over the 144 cells, as a share of the actual headcount.")
    add("")
    add(table(["Rule", "Error by cell", "Headcount expected", "Actual"],
              [[k, pct(v["wape"]), num(v["total_expected"]), num(v["total_actual"])] for k, v in m.items()], "lrrr"))
    add("")
    mult = p["rates"].multipliers                        # estimated on all twelve months, as in the projection
    tie = abs(m[best]["wape"] - m[supply.CHOSEN]["wape"]) < 0.0005
    add(f"*The chosen rule, \"{supply.CHOSEN}\", has the lowest error"
        + ("" if best == supply.CHOSEN else (f", level with \"{best}\"" if tie else f", with \"{best}\" just ahead"))
        + f". Over the twelve months, people in their first six months leave {num(mult[0], 1)} times as often as those past a year, "
        f"those between six and twelve months {num(mult[1], 1)} times. Shrinking each cell's rate towards its "
        "country and department helps the more it shrinks, all the way to one rate for all:*")
    add("")
    add(table(["Person-years borrowed from the parent", *[num(k) for k in b["shrink"]]],
              [["Error by cell", *[pct(v) for v in b["shrink"].values()]]], "l" + "r" * len(b["shrink"])))
    add("")
    add("**The projection.** The chosen rule, estimated on all twelve months, run three years from today's staff, "
        f"{num(C.SIMULATIONS)} simulations with the uncertainty of the rates themselves.")
    add("")
    add(table(["Year to 30 June", "Today's staff still here", "80% range", "Gone"],
              [[y.replace("FY", ""), num(tot.loc[y, "supply"]), f"{num(tot.loc[y, 'low'])}-{num(tot.loc[y, 'high'])}",
                num(today - tot.loc[y, "supply"])] for y in C.YEARS], "lrrr"))
    add("")
    by = s[(s["year"] == C.YEARS[-1]) & (s["country"] != "All")].groupby("department")["supply"].sum()
    now = p["today_cells"].groupby(level=1).sum()
    add(table(["Department", "Today", "June 2029", "Kept"],
              [[d, num(now[d]), num(by[d]), pct(by[d] / now[d], 0)] for d in C.DEPARTMENTS], "lrrr"))
    add("")
    add("*Departments keep about the same share because the chosen rule gives everyone the same rate: the backtest "
        "could not find a difference between departments that beat the noise. Retirements and moves between "
        "departments come in later sections, from statutory pension ages and from the skills each role shares.*")
    add("")
    add("## Method and limits")
    add("")
    add("- **One year of history.** The file holds exits only for FY2026, and leavers before it are not in it at "
        "all: rates come from twelve months, the backtest from six.")
    add("- **Promotions are reconstructed.** The date of the last promotion comes from the months since it; in the "
        "source those months are drawn for the whole staff at once, so promotion timing is weaker evidence than exit "
        "timing. The promotion rate is the year's average.")
    add("- **A constant rate.** The projection carries FY2026's rate forward; the backtest shows that within one year "
        "the rate already moved. The range covers chance and the rates' own uncertainty, not a change in the labour "
        "market.")
    C.REPORTS.mkdir(exist_ok=True)
    (C.REPORTS / "plan.md").write_text("\n".join(L) + "\n", encoding="utf-8")
