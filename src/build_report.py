"""
The plan as a report: reports/plan.md, rebuilt from the model on every run. Each figure in it is computed here, so
the text cannot drift from the numbers.
"""

import bench
import config as C
import demand
import esco_data as E
import skills
import supply
import titles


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


def dept(name: str) -> str:
    """A department's name inside a sentence: lower case, except an acronym."""
    return name if name.isupper() else name.lower()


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
        "activities, scales workforce-cost-model's two-month time to hire in proportion. Eurostat publishes vacancy "
        "rates, not times to fill: the months below are this plan's assumption, set from national rates, not a "
        "measurement:")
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
    tm, rs, tp = sk["titles"], sk["reskilling"], sk["pools"]
    v = E.version()
    add("## 4. Skills: which gaps can be filled from inside, and from where outside")
    add("")
    add(f"**Roles as ESCO sees them.** Each department and seniority band is mapped to an occupation of ESCO "
        f"{v['version']}, the EU's classification of skills and occupations, with the essential and optional skills "
        f"ESCO lists for it. The data is [job-search-agent]({C.JSA_REPO})'s copy of ESCO ({num(v['occupations'])} "
        f"occupations, {num(v['skills'])} skills, read from the ESCO API on {v['built']}), so the portfolio reads one "
        "version:")
    add("")
    add(table(["Department", "L1-L3", "L4-L6"],
              [[dep, *[occ.set_index(["department", "band"]).loc[(dep, b), "title"] for b in ("junior", "senior")]]
               for dep in C.DEPARTMENTS], "lll"))
    add("")
    ts = titles.summary(tm)
    named = tm[tm["status"] == "named"]
    add(f"**From job titles to ESCO, in five languages.** An HRIS holds titles, not ESCO codes. The organisation's "
        f"{ts['titles']} local titles, one per country, department and band (\"Kundenberater (m/w/d)\", "
        "\"Specjalista ds. kadr\", \"Teleoperador\"), go through job-search-agent's matcher, which reads ESCO's names "
        f"in Italian, Polish, German, Spanish and English. It names an occupation for {ts['named']} of them; for "
        f"the other {ts['guess'] + ts['none']} it can only guess from rarer words. Of the {ts['named']} it names, "
        f"{int((named['agreement'] == 'same').sum())} are the occupation chosen by hand above and "
        f"{int(named['agreement'].isin(['same ISCO group', 'nearby']).sum())} are close to it (\"Desarrollador de "
        "software\" reads as a software developer, the plan uses ICT application developer): the matcher proposes, "
        "someone who knows the work confirms. `python src/titles.py titles.csv` does the same for any list of titles.")
    add("")
    by = tm.groupby("country")
    add(table(["Country", "Titles", "Named", "Same as chosen", "Close", "Guessed"],
              [[C.SITES[c], len(g), int((g["status"] == "named").sum()), int((g["agreement"] == "same").sum()),
                int(g["agreement"].isin(["same ISCO group", "nearby"]).sum()), int((g["status"] == "guess").sum())]
               for c, g in ((c, by.get_group(c)) for c in C.COUNTRIES)], "lrrrrr"))
    add("")
    cs = ("Customer Service", "junior")
    best = max(((m.loc[a, b], a, b) for a in m.index for b in m.columns if a[0] != b[0]), key=lambda x: x[0])
    add(f"**How close the roles are.** The share of skills two roles have in common (optional skills count half) is "
        f"low across functions: the highest between different departments is {pct(best[0], 1)}, "
        f"{dept(best[1][0])} {best[1][1]} and {dept(best[2][0])} {best[2][1]}. A call centre agent shares "
        f"{pct(m.loc[cs, ('Sales', 'junior')], 1)} with a sales account manager "
        f"({', '.join(skills.shared_skills(cs, ('Sales', 'junior'), 4))}), "
        f"{pct(m.loc[cs, ('Operations', 'junior')], 0)} with a back office specialist. ESCO lists specific skills, "
        "and two roles share few of them word for word: the index is a floor on how transferable people are.")
    add("")
    total = float(mv["people"].sum()) if len(mv) else 0.0
    net = float(mv["net"].sum()) if len(mv) else 0.0
    add(f"**Moves the plan allows.** A person moves from a cell over demand to a cell hiring when the two roles share "
        f"at least {pct(C.MOVE_THRESHOLD, 0)} of their skills, in the same country and at the same level; retraining "
        f"takes up to {num(C.MAX_RETRAIN_MONTHS)} months, in proportion to the share of the new role's essential "
        "skills the old one lacks. "
        + (f"Over three years that is about {num(total)} people, a net {money(net)} after retraining: "
           if total >= 0.5 else "At that line no route is open: no two roles in different departments share that "
           "much. ")
        + "The plan stops backfilling first, so few cells are left over demand once the year's hires are netted "
        "against them. The answer depends on the threshold:")
    add("")
    add(table(["Skills shared at least", "People moved in three years", "Routes", "Net saving"],
              [[pct(r.threshold, 1), num(r.people), int(r.routes), money(r.net)] for r in sens.itertuples(index=False)],
              "lrrr"))
    add("")
    if len(rs):
        add(f"**What each move takes.** The routes open at {pct(min(skills.THRESHOLDS), 0)}, with the new role's "
            "essential skills the old one does not list at all. This is the training plan a move needs, and what "
            "the months of retraining are counted from:")
        add("")
        add(table(["From", "To", "Band", "Shared", "Essential skills to train", "Months", "For example"],
                  [[r["from"], r["to"], r["band"], pct(r["similarity"], 1), f"{r['to_train']} of {r['essential']}",
                    num(r["retrain_months"], 1), ", ".join(r["skills"].split("; ")[:3])]
                   for r in rs.to_dict("records")], "lllrrrl"))
        add("")
    add(f"*A call centre agent and a sales account manager share {pct(m.loc[cs, ('Sales', 'junior')], 1)}, just under "
        "the line: whether automation's freed first line becomes the sales team's junior hires is a decision about "
        "training, and the tables say what it takes and what it is worth. Mobility here is a small lever because "
        "the plan already avoids surplus; it grows with a plan that cuts demand faster than people leave.*")
    add("")
    if len(tp):
        add("**Where else to look.** Where the plan hires most into the slowest markets (FY2027 hires times months "
            "to fill a post), the ESCO occupations outside the organisation whose skills are closest to the role: "
            "people to recruit beyond the usual title, or to retrain. They are named as ESCO names them in the "
            "country's language, the words a job advert there would use.")
        add("")
        for (c, dep, b), g in tp.groupby(["country", "department", "band"], sort=False):
            add(f"*{C.SITES[c]}, {dept(dep)} ({'L1-L3' if b == 'junior' else 'L4-L6'}): "
                f"{num(g['hires'].iloc[0])} hires in FY2027, {num(g['months_to_fill'].iloc[0], 1)} months to fill a "
                "post.*")
            add("")
            add(table(["Occupation", "In English", "Skills shared"],
                      [[r["occupation"], r["english"], pct(r["similarity"], 0)] for r in g.to_dict("records")], "llr"))
            add("")


def sezione_motori(add, d: dict, ex: dict, n_checks: int) -> None:
    sim = d["years"].set_index("year")
    e = {r["year"]: r for r in ex["years"]}
    first = C.YEARS[0]
    gap = sim.loc[first, "hires"] - e[first]["hires"]
    add("## 5. Three engines, and what uncertainty costs")
    add("")
    add("The figures above come from 2,000 simulations. The [Excel model](../deliverables/strategic_workforce_plan.xlsx) "
        "and the [scenario page](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/velatura/) follow expected numbers "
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


def bench_facts(bn: dict) -> dict:
    """The figures section 7, the in-brief bullet and the README quote."""
    st, lo = bn["run"]["strict"]["units"], bn["run"]["loose"]["units"]
    t = bn["targets"]
    at_risk = t[t["risk_now"] >= bench.BENCH_RISK]
    return {"st": st, "lo": lo, "share_strict": st["internal"].sum() / st["vacancies"].sum(),
            "share_loose": lo["internal"].sum() / lo["vacancies"].sum(), "vacancies": st["vacancies"].sum(),
            "external": st["external"].sum(), "units_l6": len(t), "at_risk": at_risk,
            "no_ready": int((t["ready_now"] == 0).sum()),
            "extra": int(at_risk["extra_ready_needed"].fillna(0).sum()),
            "cannot": at_risk[at_risk["extra_ready_needed"].isna()]}


def sezione_bench(add, bn: dict) -> None:
    f = bench_facts(bn)
    st, lo, w = f["st"], f["lo"], bn["women"]
    by = st.groupby("level")[["posts_today", "ready_now", "ready_later", "vacancies", "internal", "external"]].sum()
    lby = lo.groupby("level")[["vacancies", "internal"]].sum()
    add("## 7. Leadership bench: can the organisation fill its own management posts?")
    add("")
    add("The engine above promotes people at each level's historical rate and buys the rest. A succession review asks "
        "it the other way round: when a management post (L4 to L6) falls vacant, is someone ready one level below, in "
        "the same site and department? *Ready* here means rated 4 or 5 and at least two years in the level; people "
        "rated 4 or 5 with less time become ready when they reach two years. Posts follow the plan's demand, people "
        f"leave at its exit rate, and vacancies are filled from the top down, ready successors first, "
        f"{num(bench.BENCH_SIMS)} times.")
    add("")
    add(table(["Level", "Posts today", "Ready now below", "Ready within three years", "Vacancies in three years",
               "Filled from inside", "Bought outside", "From inside, if rated 3 counts"],
              [[L, num(v.posts_today), num(v.ready_now), num(v.ready_later), num(v.vacancies),
                f"{num(v.internal)} ({pct(v.internal / v.vacancies, 0)})", num(v.external),
                pct(lby.loc[L, "internal"] / lby.loc[L, "vacancies"], 0)] for L, v in by.iterrows()], "lrrrrrrr"))
    add("")
    add(f"**About {pct(f['share_strict'], 0)} of the {num(f['vacancies'])} management vacancies of the next three "
        f"years can be filled from inside; {num(f['external'])} have to be bought.** The answer rests on the "
        f"definition of ready more than on anything else in this plan: if a rating of 3 with two years in the level "
        f"is enough, {pct(f['share_loose'], 0)} are filled from inside. Which one the organisation uses is a "
        "decision to take before the plan, not a detail of it.")
    add("")
    add(f"**Directors are the thin layer.** Of the {f['units_l6']} sites and departments with director (L6) posts, "
        f"{f['no_ready']} have no L5 ready today, and in {len(f['at_risk'])} the chance of having to buy a director "
        f"in three years is {pct(bench.BENCH_RISK, 0)} or more:")
    add("")
    rows = []
    for x in f["at_risk"].sort_values("risk_now", ascending=False).itertuples(index=False):
        need = (f"{num(x.extra_ready_needed)} more" if x.extra_ready_needed == x.extra_ready_needed
                else f"not reachable: {num(x.below)} L5s for {num(x.posts_2029)} director posts")
        rows.append([f"{C.SITES[x.country]}, {dept(x.department)}", num(x.posts), num(x.below), num(x.ready_now),
                     pct(x.risk_now, 0), need])
    add(table(["Site and department", "Director posts", "L5s", "Ready now", "Chance of buying a director",
               f"Ready L5s to bring it under {pct(bench.BENCH_RISK, 0)}"], rows, "lrrrrl"))
    add("")
    add(f"*Developing {num(f['extra'])} of today's L5s to ready-now across these units brings each under "
        f"{pct(bench.BENCH_RISK, 0)}; where the layer below is too thin for that, the director is bought or the "
        "successor comes from another site or department, which this review does not model. Each post filled "
        f"from inside moves the vacancy a level down, where contractor cover costs less: {money(bn['value'])} over "
        "three years at the plan's premium and time to hire, before what an insider's shorter learning curve is "
        "worth.*")
    add("")
    women = listing(f"{L}: {pct(w[L][0], 0)} of posts, {pct(w[L][1], 0)} of the ready successors" for L in w)
    add(f"*Women's share ({women}). Filling from the bench would hold or raise women's share of management at "
        "every level; [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics) shows where "
        "promotion decisions, not the bench, can still undo it. The readiness rule, the seed "
        f"({bench.BENCH_SEED}) and every assumption are in `src/bench.py`; the figures by unit in "
        "[bench.csv](bench.csv) and [bench_targets.csv](bench_targets.csv).*")
    add("")


def listing(items) -> str:
    items = list(items)
    return items[0] if len(items) == 1 else "; ".join(items[:-1]) + "; " + items[-1]


def wcm_months() -> int:
    import wcm
    return int(wcm.CONFIG.TIME_TO_HIRE)


def write(b: dict, p: dict, d: dict | None = None, sk: dict | None = None, ex: dict | None = None,
          n_checks: int = 0, sv: dict | None = None, bn: dict | None = None) -> None:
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
    if bn is not None:
        bf = bench_facts(bn)
        add(f"- **About {pct(bf['share_strict'], 0)} of management vacancies can be filled from inside, and the "
            f"definition of ready decides it** ({pct(bf['share_loose'], 0)} if a rating of 3 counts). Directors are "
            f"the thin layer: {bf['no_ready']} of {bf['units_l6']} sites and departments have no L5 ready today "
            "(section 7).")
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
    if bn is not None:
        sezione_bench(add, bn)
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
