"""
The plan as a report: reports/plan.md, rebuilt from the model on every run. Each figure in it is computed here, so
the text cannot drift from the numbers.
"""

import config as C
import demand
import skills
import supply


def money(x: float) -> str:
    return f"€{x / 1e6:,.1f}M"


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


def sezione_domanda(add, d: dict) -> None:
    y = d["years"].set_index("year")
    bd = d["by_department"]
    last = C.YEARS[-1]
    add("## 2. Demand, the gap and how to close it")
    add("")
    add(f"**Demand.** FY2027 is [workforce-cost-model]({C.WCM_REPO})'s headcount plan, by department, applied to "
        "today's staff: the two repositories plan the same year the same way (its settings are copied at commit "
        f"{C.WCM_COMMIT} with a pinned checksum). FY2028 and FY2029 follow the business's drivers: work volume, "
        f"productivity, and automation taking {pct(C.AUTOMATION['rate'], 0)} a year off Customer Service's first two "
        "levels; HR keeps today's ratio to everyone else. The drivers are illustrative, set in config.py: a client "
        "would bring its own.")
    add("")
    add(table(["Year to 30 June", "Demand", "Today's staff still here", "Gap", "Hires", "80% range",
               "Over demand"],
              [[yr.replace("FY", ""), num(y.loc[yr, "demand"]), num(y.loc[yr, "supply"]), num(y.loc[yr, "gap"]),
                num(y.loc[yr, "hires"]), f"{num(y.loc[yr, 'hires_low'])}-{num(y.loc[yr, 'hires_high'])}",
                num(y.loc[yr, "surplus"])] for yr in C.YEARS], "lrrrrrr"))
    add("")
    surv = d["survival"]
    add(f"*The first year's hires exceed its gap because hires leave too: at the new joiner's rate, {pct(surv[0], 0)} of a year's "
        f"hires are still here after one year, {pct(surv[1], 0)} after two, {pct(surv[2], 0)} after three. "
        "\"Over demand\" is staff above what a cell needs: expected over the simulations, because supply varies "
        "and an extra person in one cell does not fill a gap in another. Most of it sits at L2, where L1's fast "
        "promotions arrive faster than L2 needs them.*")
    add("")
    add(table(["Department", "Today", f"Demand {last[2:]}", f"Still here {last[2:]}", "Hires in three years"],
              [[dep, num(r["today"]), num(r[f"demand_{last}"]), num(r[f"supply_{last}"]), num(r["hires"])]
               for dep, r in bd.iterrows()], "lrrrr"))
    add("")
    add("**The cost.** Every figure is priced with workforce-cost-model's employer-cost rules on each cell's average "
        "pay today, without pay reviews: what the plan costs at today's prices.")
    add("")
    add(table(["Year to 30 June", "People", "Recruiting", "Contractors while hiring", "Staff over demand"],
              [[yr.replace("FY", ""), money(y.loc[yr, "people_cost"]), money(y.loc[yr, "hiring_cost"]),
                money(y.loc[yr, "contractor_cost"]), money(y.loc[yr, "surplus_cost"])] for yr in C.YEARS],
              "lrrrr"))
    add("")
    add(f"*Contractors cover each vacancy for as long as it takes to fill, at {num(C.CONTRACTOR_PREMIUM, 1)} times "
        f"the loaded cost (illustrative): workforce-cost-model's {wcm_months()} months, scaled by how tight each "
        "market is (section 3).*")
    add("")


def sezione_fonti(add, d: dict) -> None:
    import numpy as np

    import sources
    sp = d["supply"]
    people, py = sp["today"], sp["pension_years"]
    long = sources.pension_years(people, long_career=True)
    ret = sp["retirements"]
    add("## 3. What official sources change")
    add("")
    add("**Pension ages, read in the texts.** Each person still here retires in the year they reach their "
        "statutory age:")
    add("")
    add(table(["Country", "Statutory age", "Source"],
              [["Italy", "67 in 2026, 67 and 1 month in 2027, 67 and 3 months from 2028",
                "INPS circular 28 of 16 March 2026, on the 2026 budget law"],
               ["Poland", "60 for women, 65 for men", "Pension act, art. 24(1), consolidated text Dz.U. 2026 poz. 1533"],
               ["Germany", "66 and 2 months (born 1959) rising to 66 and 10 months (1963); 67 from 1964",
                "SGB VI § 235(2); § 35 for 1964 on"],
               ["Spain", "66 and 10 months in 2026, 67 from 2027; 65 with 38 years 6 months of contributions",
                "LGSS, seventh transitional provision"]], "lll"))
    add("")
    within = lambda t, n: int((t <= n).sum())
    add(f"*This workforce is young (median age {int(np.median(people['age'].astype(int)))}): {within(py, 3)} people "
        f"reach their pension age within the plan, and about {num(sum(ret.values()), 1)} of them are expected to "
        f"still be here to retire; {within(long, 3)} if every Spaniard aged 62 or more had a long career. In ten "
        f"years it is {within(py, 10)}, {int(((py <= 10) & (people['country'] == 'PL') & (people['gender'] == 'F')).sum())} "
        "of them Polish women, whose pension age is five years lower. Retirement is not this plan's risk; the "
        "labour market is.*")
    add("")
    hm = d["hire_months"]
    pv = hm.pivot(index="department", columns="country", values="months").reindex(C.DEPARTMENTS)[C.COUNTRIES]
    add("**How tight each market is.** Eurostat's job vacancy rate (jvs_q_r21, NACE Rev. 2.1, the four quarters to "
        "September 2026) for the sector closest to each department's work, against the EU's rate for all "
        "activities, scales workforce-cost-model's two-month time to hire:")
    add("")
    add(table(["Months to fill", *C.COUNTRIES],
              [[dep, *[num(pv.loc[dep, c], 1) for c in C.COUNTRIES]] for dep in C.DEPARTMENTS], "lrrrr"))
    add("")
    jvr = sources.vacancy_rate()
    add(f"*Munich's customer service market is the tightest: {num(jvr[('DE', 'O')], 1)}% of posts in "
        f"administrative and support activities stand vacant in Germany, against {num(jvr[('EU27_2020', 'B-T')], 1)}% "
        "across all EU activities. In Spain, and in most Polish sectors, the rates would put time to hire under a month, so the floor of one month applies. The "
        "sector is a proxy: a department hires from more than one. Italy has no published rate for finance, so its "
        "all-activity rate stands in.*")
    add("")


def sezione_competenze(add, sk: dict) -> None:
    m, mv, sens, occ = sk["matrix"], sk["moves"], sk["sensitivity"], sk["occupations"]
    add("## 4. Skills: which gaps can be filled from inside")
    add("")
    add("**Roles as ESCO sees them.** Each department and seniority band is mapped to an occupation of ESCO, the EU's "
        "classification of skills and occupations (REST API, read on "
        f"{occ['read'].iloc[0]}), with the essential and optional skills ESCO lists for it:")
    add("")
    add(table(["Department", "L1-L3", "L4-L6"],
              [[dep, *[occ.set_index(["department", "band"]).loc[(dep, b), "title"] for b in ("junior", "senior")]]
               for dep in C.DEPARTMENTS], "lll"))
    add("")
    cs = ("Customer Service", "junior")
    best = max(((m.loc[a, b], a, b) for a in m.index for b in m.columns if a != b), key=lambda x: x[0])
    add(f"**How close the roles are.** The share of skills two roles have in common (optional skills count half) is "
        f"low across functions: the highest between different roles is {pct(best[0], 0)}, "
        f"{best[1][0].lower()} {best[1][1]} and {best[2][0].lower()} {best[2][1]}. A call centre agent shares "
        f"{pct(m.loc[cs, ('Sales', 'junior')], 1)} with a sales account manager "
        f"({', '.join(skills.shared_skills(cs, ('Sales', 'junior'), 4))}), "
        f"{pct(m.loc[cs, ('Operations', 'junior')], 0)} with a back office specialist. ESCO lists specific skills, "
        "and two roles share few of them word for word: the index is a floor on how transferable people are.")
    add("")
    total = float(mv["people"].sum()) if len(mv) else 0.0
    net = float(mv["net"].sum()) if len(mv) else 0.0
    add(f"**Moves the plan allows.** A person moves from a cell over demand to a cell hiring when the two roles share "
        f"at least {pct(C.MOVE_THRESHOLD, 0)} of their skills, in the same country and at the same level; retraining "
        f"takes up to {num(C.MAX_RETRAIN_MONTHS)} months, less the closer the roles. Over three years that is about "
        f"{num(total)} people, a net {money(net)} after retraining: the plan stops backfilling first, so few cells "
        "are left over demand once the year's hires are netted against them. The answer depends on the threshold:")
    add("")
    add(table(["Skills shared at least", "People moved in three years", "Routes", "Net saving"],
              [[pct(r.threshold, 1), num(r.people), int(r.routes), money(r.net)] for r in sens.itertuples(index=False)],
              "lrrr"))
    add("")
    add(f"*A call centre agent and a sales account manager share {pct(m.loc[cs, ('Sales', 'junior')], 1)}, just under "
        "the line: whether automation's freed first line becomes the sales team's junior hires is a decision about "
        "training, and the table says what it is worth. Mobility here is a small lever because the plan already "
        "avoids surplus; it grows with a plan that cuts demand faster than people leave.*")
    add("")


def sezione_motori(add, d: dict, ex: dict, n_checks: int) -> None:
    sim = d["years"].set_index("year")
    e = {r["year"]: r for r in ex["years"]}
    first = C.YEARS[0]
    gap = sim.loc[first, "hires"] - e[first]["hires"]
    add("## 5. Three engines, and what uncertainty costs")
    add("")
    add("The figures above come from 2,000 simulations. The [Excel model](../deliverables/strategic_workforce_plan.xlsx) "
        "and the [scenario tool](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/) follow expected numbers "
        "with the same rules, written once in Python (src/engine.py), once in formulas and once in JavaScript: the "
        f"workbook is checked against Python on {n_checks:,} values and recalculated by LibreOffice in CI, the tool on "
        "every value of six scenarios.")
    add("")
    add(table(["Year to 30 June", "Still here, simulated", "Still here, expected", "Hires, simulated",
               "Hires, expected"],
              [[y.replace("FY", ""), num(sim.loc[y, "supply"]), num(e[y]["supply"]), num(sim.loc[y, "hires"]),
                num(e[y]["hires"])] for y in C.YEARS], "lrrrr"))
    add("")
    add(f"*Supply agrees to about one person. Hires do not: in FY2027 the simulations need {num(gap)} more than the "
        "expected plan. That is the cost of uncertainty: in some draws a team loses more people than expected and "
        "must hire, in others it loses fewer, and the spare person in one team cannot fill a gap in another. A plan "
        "built on averages under-hires; the report's figures include the difference.*")
    add("")


def sezione_sensibilita(add, sv: dict) -> None:
    t, r, dep = sv["tornado"], sv["retention"], sv["by_department"].set_index("department")
    base = sv["base"]
    first = r.iloc[0]

    def lever(row) -> str:
        if row["lever"] == "automation":
            return f"{pct(row['low'], 0)} / {pct(row['high'], 0)} a year"
        if row["lever"] == "premium":
            return f"{num(row['low'], 1)} / {num(row['high'], 1)} times the loaded cost"
        return f"{num(row['low'], 2)} / {num(row['high'], 2)} times the base"

    def signed(x: float) -> str:
        return ("+" if x > 0.5 else "") + num(x) if abs(x) >= 0.5 else "0"

    def signed_money(x: float) -> str:
        return ("+" if x > 0 else "-") + money(abs(x)) if abs(x) >= 5e4 else "€0.0M"

    add("## 6. What moves the plan, and what a point of attrition is worth")
    add("")
    add("Each of the plan's five settings moved alone to a plausible low and high, the others held at the base, through "
        "the expected-value engine of section 5 (base: "
        f"{num(base['hires'])} hires and {money(base['transition'])} of recruiting and contractor cover in three years). "
        "Sorted by how far each moves the cost of closing the gap:")
    add("")
    add(table(["Assumption", "Low / high", "Hires, low", "Hires, high", "Cost, low", "Cost, high"],
              [[row["assumption"], lever(row), signed(row["hires_low"]), signed(row["hires_high"]),
                signed_money(row["cost_low"]), signed_money(row["cost_high"])] for _, row in t.iterrows()], "llrrrr"))
    add("")
    top = t.iloc[0]
    ex, gr = t.set_index("lever").loc["exit_x"], t.set_index("lever").loc["growth_x"]
    net = r["transition_saved"] - r["surplus_change"]
    losing = r[net < 0]
    add(f"*The exit rate's range is the backtest's own: in January-June 2026 {pct(sv['swing'] - 1, 0)} more people left "
        "than July-December's rate implied, so the rate is moved that far either way. The other ranges are "
        f"illustrative. {top['assumption']} moves the cost most and no hires at all: it prices the same vacancies "
        f"for longer. Of the levers that change how many people to hire, the exit rate and growth are level "
        f"({num(min(abs(gr['hires_low']), abs(ex['hires_low'])))} to {num(max(gr['hires_high'], ex['hires_high']))} "
        "hires either way), and the exit rate is the one HR can move.*")
    add("")
    add(f"**A point of attrition.** The chosen rule's yearly exit probability is {pct(first['exit_from'])}. Lower by "
        "one, two or three points, over the three years:")
    add("")
    add(table(["Yearly exit probability", "Hires saved", "Recruiting and contractors saved",
               "Cost of staff over demand", "Net"],
              [[f"{pct(row['exit_from'])} to {pct(row['exit_to'])}", num(row["hires_saved"]),
                money(row["transition_saved"]), "+" + money(row["surplus_change"]),
                signed_money(row["transition_saved"] - row["surplus_change"])] for _, row in r.iterrows()], "lrrrr"))
    add("")
    add(f"*A point saves about {num(first['hires_saved'])} hires and {money(first['transition_saved'])}, but "
        f"{pct(first['surplus_change'] / first['transition_saved'], 0)} of that comes back as staff over demand: demand is fixed cell by cell, and people who stay where the plan "
        "shrinks (Customer Service's automated first line) or where promotions arrive faster than posts (L2, L5-L6) "
        "are people the plan no longer needs there. "
        + (f"From {num(losing.iloc[0]['cut'] * 100)} points on, a company-wide cut costs more than it saves. "
           if len(losing) else "") + "Where it pays depends on the department:*")
    add("")
    add(table(["Department", "Hires saved", "Recruiting and contractors saved", "Cost of staff over demand", "Net"],
              [[d, num(dep.loc[d, "hires_saved"]), money(dep.loc[d, "transition_saved"]),
                "+" + money(dep.loc[d, "surplus_added"]), signed_money(dep.loc[d, "net"])] for d in C.DEPARTMENTS],
              "lrrrr"))
    add("")
    best = dep["net"].idxmax()
    add(f"*Retention money belongs where the plan hires: in {best} a point is worth a net "
        f"{money(dep.loc[best, 'net'])} over three years, in Customer Service it costs "
        f"{money(-dep.loc['Customer Service', 'net'])}. The figures count only recruiting and contractor cover, not "
        "the output lost while a new hire learns the job, so they are a floor for what retention is worth; and they "
        "assume staff over demand are carried, not redeployed (section 4 says how far mobility helps).*")
    add("")


def wcm_months() -> int:
    import wcm
    return int(wcm.CONFIG.TIME_TO_HIRE)


def write(b: dict, p: dict, d: dict | None = None, sk: dict | None = None, ex: dict | None = None,
          n_checks: int = 0, sv: dict | None = None) -> None:
    d = demand.plan() if d is None else d
    sk = skills.run(d) if sk is None else sk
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
    yrs = d["years"].set_index("year")
    add(f"- **To meet the plan the employer hires about {num(yrs['hires'].sum())} people in three years** "
        f"({num(yrs.loc[C.YEARS[0], 'hires'])} in FY2027, 80% range {num(yrs.loc[C.YEARS[0], 'hires_low'])}-"
        f"{num(yrs.loc[C.YEARS[0], 'hires_high'])}), more than the gap, because "
        f"{pct(1 - d['survival'][0], 0)} of hires leave within their first year. Recruiting and contractor cover "
        f"while vacancies are open cost {money((yrs['hiring_cost'] + yrs['contractor_cost']).sum())} over the three "
        "years, with workforce-cost-model's cost per hire and time to hire.")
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
    add("*Departments keep about the same share because the chosen rule gives everyone the same exit rate: the "
        "backtest could not find a difference between departments that beat the noise. Promotions are the one "
        "exception to the backtest's choice: it cannot judge them, because the source rebuilds promotion dates from "
        "the months since the last one, and the first half-year shows three times the second's rate. One rate for "
        "all would push L5 into L6 at L1's pace, so the projection promotes at each level's own rate over the year "
        f"({', '.join(f'{lv} {pct(v, 0)}' for lv, v in p['rates'].level_promo.items() if v)}).*")
    add("")
    sezione_domanda(add, d)
    sezione_fonti(add, d)
    sezione_competenze(add, sk)
    if ex is not None:
        sezione_motori(add, d, ex, n_checks)
    if sv is not None:
        sezione_sensibilita(add, sv)
    add("## Method and limits")
    add("")
    add("- **One year of history.** The file holds exits only for FY2026, and leavers before it are not in it at "
        "all: rates come from twelve months, the backtest from six.")
    add("- **Promotions are reconstructed.** The date of the last promotion comes from the months since it; in the "
        "source those months are drawn for the whole staff at once, so promotion timing is weaker evidence than exit "
        "timing. The promotion rate is the year's average.")
    add("- **Hires do not get promoted** in the plan, and they all start on the first day of the year: small "
        "simplifications that make the hires needed slightly too low in later years.")
    add("- **A constant rate.** The projection carries FY2026's rate forward; the backtest shows that within one year "
        "the rate already moved. The range covers chance and the rates' own uncertainty, not a change in the labour "
        "market.")
    C.REPORTS.mkdir(exist_ok=True)
    (C.REPORTS / "plan.md").write_text("\n".join(L) + "\n", encoding="utf-8")
