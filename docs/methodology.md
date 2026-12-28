# Methodology

Every number in [the report](../reports/plan.md) is produced by `src/`. This note gives the reasoning a workforce
planning or people analytics colleague would ask for: each choice, the alternative rejected, and where the result
stops being trustworthy. The calendar and the decisions it feeds are in [playbook.md](playbook.md); the forms are in
[templates/](../templates/).

## 1. The data

The employee file is the portfolio's synthetic organisation (the same people as
[hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics)), read at a pinned checksum: a changed file
stops the build. It holds a snapshot on 30 June 2026 and the twelve months of exits before it. That one year is the
binding constraint on every method below, and the report says so wherever it matters.

## 2. Supply ([src/supply.py](../src/supply.py))

**A Markov model on cells.** Each person sits in a cell (country, department, level: 144 cells). Each year they
leave, are promoted one level in the same department, or stay. Exits and promotions compete: with hazards
h<sub>e</sub> and h<sub>p</sub>, P(exit) = h<sub>e</sub> / (h<sub>e</sub> + h<sub>p</sub>) x (1 - e<sup>-(h<sub>e</sub>
+ h<sub>p</sub>)</sup>), and the same for promotion. *Alternative rejected:* a regression on individual
characteristics, which needs more history than a year to be stable and answers "who" when the plan needs "how many,
where".

**Chosen by a backtest, not by taste.** Seven rules, from "nobody leaves" to each cell's own rate with tenure, are
estimated on July-December 2025 only, project the staff of 31 December 2025 to 30 June 2026 and are scored against
where those people actually were. The score is the weighted absolute percentage error over cells (sum of absolute
misses over actual headcount), because a plan is wrong cell by cell, not only in total.

| Choice | Why | Alternative rejected |
|---|---|---|
| **One exit rate for all, raised in the first year** | Lowest backtest error (7.3%); each cell's own rate misses by 12.7% | Cell rates: six months of exits cannot tell a cell's rate from its noise |
| **Shrinkage tested, then not needed** | Borrowing person-years from the parent (country and department) helps the more it borrows, all the way to one rate | A fixed shrinkage chosen by eye |
| **Tenure multiplier** (under six months, six to twelve, a year or more) | New joiners leave 2.3 times as often; the multiplier fades as the cohort ages | A flat rate, which misplaces exits in time and under-plans hires |
| **Promotions at each level's own rate** | The source rebuilds promotion dates, so the backtest cannot judge them; one rate would push L5 to L6 at L1's pace | The backtest's choice applied blindly |

**Uncertainty.** 2,000 simulations draw each person's fate and the rates themselves (from their sampling
distribution), so the 80% range covers chance and estimation error. **Coverage is checked:** 92% of cells with ten
people or more fell inside their range in the backtest; the company total did not, because more people left in
January-June than the first half's rate implies. The range does not cover a change in the labour market, and the
report says so rather than widening it until it passes.

**Retirements** come from statutory pension ages read in the legal texts (section 6), applied to each person still
here.

## 3. Demand ([src/demand.py](../src/demand.py))

FY2027 is [workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model)'s headcount plan, by department,
copied at a pinned commit and checksum, so the two repositories plan the same year the same way. FY2028-FY2029
follow drivers: volume growth, productivity and automation of Customer Service's first two levels; HR keeps today's
ratio to the rest. *The drivers are illustrative:* they are the settings a client replaces first, and the
[demand driver worksheet](../templates/en/demand-driver-worksheet.md) is how to collect them.

*Alternative rejected:* demand as a top-down headcount number. A plan by cell is what lets supply, hires and cost
be compared where the work is.

## 4. Hires, and why there are more than the gap

Hires are solved year by year against the survivors of earlier hires: a hire survives n years with probability
e<sup>-h x (m<sub>first</sub> + n - 1)</sup>, where m<sub>first</sub> is the first-year multiplier. 22% of hires
leave within their first year, so the first year's hires exceed its gap. Hires are computed **in each simulation**
and averaged, not computed once at average supply: in a draw where a team loses more people than expected it must
hire, and a spare person in one team cannot fill a gap in another. The difference (61 hires in FY2027) is the cost
of uncertainty, shown in report section 5.

**Staff over demand** are not made redundant in the plan: they are left to leave on their own and cost until they
do. That is the conservative reading for the four countries, where reducing headcount is slow and regulated.

## 5. Cost

Every figure uses workforce-cost-model's employer-cost rules on each cell's average pay today, without pay
reviews or inflation: the plan at today's prices. Recruiting is workforce-cost-model's cost per hire by country.
A contractor covers each vacancy while it is open, at an illustrative 1.4 times the loaded cost, for
workforce-cost-model's two-month time to hire scaled by how tight the market is (section 6).

## 6. Official sources ([src/sources.py](../src/sources.py))

| Input | Source | How it is used |
|---|---|---|
| Pension ages | INPS circular 28 of 16 March 2026; Polish pension act art. 24(1), Dz.U. 2026 poz. 1533; SGB VI § 235(2) and § 35; LGSS seventh transitional provision | A person still here leaves in the year they reach their statutory age |
| Market tightness | Eurostat job vacancy rate (jvs_q_r21, NACE Rev. 2.1, four quarters to September 2026), sector closest to each department, against the EU all-activity rate | Scales the time to hire, floor one month |
| Skills | ESCO v1.2.0 from the ESCO REST API, read on 8 December 2026 by job-search-agent, pinned to a commit and checksum | Role similarity, reskilling, talent pools, job titles |

Each fetch script splits fetching from parsing, and the tests parse a captured payload offline. The vacancy sector
is a proxy (a department hires from more than one); Italy publishes no rate for finance, so its all-activity rate
stands in.

## 7. Skills and mobility ([src/skills.py](../src/skills.py))

Each department and band (L1-L3, L4-L6) is mapped to an ESCO occupation. Two roles' closeness is a **weighted
Jaccard index** of their skills, optional skills counting half: shared skills over skills either role needs. A
person moves from a cell over demand to a cell hiring when the roles share at least 10%, in the same country and
level; retraining takes up to six months, in proportion to the share of the new role's essential skills the old one
does not list. The threshold is a setting, so the report gives the answer at five thresholds, and lists for each
route the essential skills to train. *Limit:* ESCO lists specific skills, and two roles share few word for word; the
index is a floor on transferability, not a measure of it.

**One ESCO for the portfolio.** The occupations, their skills and their names come from
[job-search-agent](https://github.com/D0M3N1C0X/job-search-agent), installed at a pinned commit
(`requirements.txt`): its packed ESCO v1.2.0 and its occupation matcher. Skill URIs and full names come from the crawl
it keeps on its `esco` branch, read by `src/fetch_esco.py` at a pinned commit and SHA-256; `src/esco_data.py` stops
the build if the two do not line up skill by skill.

**Job titles** ([src/titles.py](../src/titles.py)). A title is read as the longest run of its words that is an ESCO
name of an occupation in Italian, Polish, German, Spanish or English, or a title job-search-agent lists for one ("HR
manager"); a title no name covers gets guesses from its rarer words, marked as guesses. Each proposal is compared
with the occupation chosen by hand (same, same ISCO group, nearby, different). The plan uses the confirmed mapping:
the matcher proposes, a person confirms.

**Talent pools.** For the three cells with the most FY2027 hires times months to fill a post, the five ESCO
occupations with the highest skills overlap with the role, the twelve mapped occupations and their own broader or
narrower ones left out, named in the country's language.

## 8. Three engines ([src/engine.py](../src/engine.py))

The simulation is the reference. An expected-value engine follows the same rules without the variation, written
three times: Python, Excel formulas and JavaScript. The workbook is reconciled with Python on 750 values and
recalculated by LibreOffice in CI; the tool's JavaScript reproduces Python on every value of six scenarios. Three
implementations of one rule set catch the errors one implementation hides, and give finance a model it can audit
without code.

## 9. What moves the plan ([src/sensitivity.py](../src/sensitivity.py))

**One lever at a time.** Each of the five settings (exit rate, demand growth after FY2027, automation, time to hire,
contractor premium) is moved to a low and a high value with the others at the base, and the change in three-year
hires and in recruiting plus contractor cost is read off the expected-value engine. Sorted by size, it is the order
in which to check the assumptions. *Alternative rejected:* a joint Monte Carlo over all settings, which would need
distributions nobody can defend for illustrative drivers; one-at-a-time ranges are honest about being settings.

**The exit rate's range comes from the data.** In January-June 2026, 19% more people left than July-December's rate
implied (the backtest's own miss). That swing is used either way.

**The value of a point of attrition.** The yearly exit probability is cut by one, two and three points, and the
hires and recruiting and contractor cost saved are set against the cost of staff over demand that the people kept
create, department by department. People move only within their department in the model, so the company-wide cut
read by department equals a cut in that department alone (HR's demand, which follows the rest, is the one
second-order exception). *What it leaves out:* the output lost while a new hire learns the job, so the figures are a
floor for what retention is worth; and it assumes staff over demand are carried, not redeployed.

## 10. Leadership bench ([src/bench.py](../src/bench.py))

**The question turned round.** The engine promotes at each level's historical rate and buys the rest; a succession
review asks, for each management post (L4 to L6) that falls vacant, whether someone is ready one level below in the
same site and department.

**Ready.** Rated 4 or 5 and at least 24 months in the level; people rated 4 or 5 with fewer months become ready in
the plan year they reach 24. A looser rule (rated 3 or more) runs alongside, because the answer rests on it. Someone
promoted is not ready again within the three years.

**The simulation.** Counts by site, department and level, in groups: people not ready, ready successors by the year
they become ready, the year's promotions and the year's external hires. Each year, every group loses people at the
plan's exit probability (one baseline times the tenure multiplier, averaged over the group's members; hires at the
new joiner's rate). Posts at L4-L6 follow the engine's demand, rounded. Vacancies are filled from the top down, L6 from
ready L5s, then L5, then L4, the longest-ready first; a promotion opens a post below, filled in the same pass. The
rest is bought. 2,000 draws with seed 2030, separate from the plan's.

**Bench targets.** For each unit with director posts, ready-now L5s are added one at a time, taken from today's L5s
not yet ready, until the chance of buying a director falls under 20%; the search stops at six or at the L5s
available, and says so.

**Value.** A post filled from inside moves its vacancy one level down: the plan's contractor cover (time to hire ×
premium × loaded cost) at the level less the same at the level below. Cost per hire is the same either way.

*What it leaves out:* retirements (about four people in three years), successors from another site or department,
promotions skipping a level, and a hire becoming ready within the horizon. Readiness is two fields of the HRIS, not a
talent review; on real data the review's own ready-now list replaces the rule.

## 11. The company tool ([src/company_plan.py](../src/company_plan.py))

The [tool](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/) plans any employer from its own staff list. It
keeps what the report learned and drops what a stranger's file cannot support.

| Choice | Why | Alternative rejected |
|---|---|---|
| **Two rates, first year and after** | The rule that won the backtest here (section 2), in the simplest form that keeps newcomers apart | A rate per department: section 2 shows a year cannot tell it from noise. It can still be typed in |
| **Rates from the file, only with ten leavers or more** | Under ten, the page says so and uses a labelled example | A rate from three leavers, printed with a decimal |
| **A test on the company's own past** | Rates from one stretch, leavers of the next, inside or outside the range; twelve months each if the file goes back two years, six if not | Asking for trust |
| **Contract ends, known exits and pension ages on their day** | They are dates, not probabilities; they are left out of the turnover rate | One rate for every exit |
| **Moves before hires, never dismissals** | People over the need are shown until turnover absorbs them; reducing staff is a decision with its own law | A plan that cuts by itself |
| **Only moves that last** | A move is proposed if the first unit stays over its need and the second under it in every later year | Moving people twice |

**The range** adds the chance in each person's fate and the uncertainty of a rate estimated from n leavers (1/n in
relative terms), at 80%. Like the report's, it does not cover a change of climate.

**Why its Velatura figure is not the report's.** The tool finds 2,363 of 3,443 still here in June 2029; the report
2,418. The report uses three tenure bands and lets promotions compete with exits, cell by cell; the tool uses two bands
and no promotions. Hires differ for the same reason and because the report solves them in each simulation
(section 4): the tool's 1,776 are hires at average supply.

**Moves.** Three kinds, in this order: another site with the same job, another job in the same site, another country
with the same job. The share of people who accept is an assumption the user sets (50% to start). The page quotes the
main rule on transfers in each country, read on 23 December 2026: Civil Code art. 2103 (Italy), Labour Code art. 42
(Poland), Works Constitution Act § 99 (Germany), Workers' Statute art. 40 (Spain).

**One set of rules with the People budget.** The rules that price a person are
[workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model)'s own JavaScript, copied unchanged at a pinned
commit and checksum (`web/budget/`): the two tools cannot disagree on what a person costs. Files, numbers, dates and codes
are read by the [modules all the HR tools share](https://github.com/D0M3N1C0X/d0m3n1c0x.github.io/tree/main/design)
(`web/design/`, checksums in `tests/shared.sha256`), so they cannot disagree on what a cell says either.

**Checked** by `tests/test_company_plan.py` (cases worked out by hand; nobody disappears or is counted twice),
`tests/js/check_plan.mjs` (the JavaScript against Python in 26 plans) and `tests/e2e/` (a real browser).

## 12. What changes on real data

| Here | In a real organisation |
|---|---|
| One year of exits, promotion dates rebuilt | Ask for three years of exits and real promotion events; re-run the backtest on several half-years, not one |
| Illustrative drivers after FY2027 | Collect them from the business with evidence and an owner ([worksheet](../templates/en/demand-driver-worksheet.md)) |
| Staff over demand carried until they leave | Try moves between sites and jobs in the [tool](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/), and check in each country the rules and timing that apply to any reduction, with legal counsel |
| Today's pay, no inflation | Add pay review assumptions from the budget; the cost per hire and contractor rates from procurement |
| Readiness from rating and time in level | The talent review's ready-now and ready-later lists, by post, with the successors' own mobility |
| One snapshot | Refresh quarterly ([review record](../templates/en/quarterly-plan-review.md)) and score each forecast against what happened |
