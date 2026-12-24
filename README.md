<a href="https://d0m3n1c0x.github.io/strategic-workforce-plan/"><img src="site-assets/cover.svg" alt="Who stays, and who to hire. Without hiring, 3,443 people today become 2,418 in three years." width="100%"></a>

# Strategic workforce plan

**How many of today's people will the organisation still have in three years, where are the gaps, and how does it
close them?** A strategic workforce plan for the 4,000-person employer the rest of this portfolio analyses, in
Milan, Kraków, Munich and Barcelona: the same people as in
[hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics),
[workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model) and
[pay-transparency-readiness-kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit).

**[Read the report](https://d0m3n1c0x.github.io/strategic-workforce-plan/)** ·
**[Plan your own company](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/)** ·
**[One-page brief (PDF)](deliverables/brief.pdf)** ·
[Excel model](deliverables/strategic_workforce_plan.xlsx)

<p align="center"><sub>Runs on <b>Velatura</b>, the fictional company this portfolio's HR projects share: 4,000 people in Milan, Kraków, Munich and Barcelona, one employee file, one org chart (<a href="https://github.com/D0M3N1C0X/hr-people-analytics/tree/main/data#org---the-organisation-the-portfolio-shares">the register</a>). <a href="https://d0m3n1c0x.github.io/cases/one-organisation.html">Read them as one story</a>.</sub></p>

<!-- portfolio-status:start · generated from d0m3n1c0x.github.io/map/portfolio.json by tools/map.py; edit there, not here -->
> **Status: synthetic demo.** The forecasts are scored on months they never saw. The people are invented, and time to hire is an assumption, not a measurement. Last checked: 21 December 2026.
<!-- portfolio-status:end -->

## What it finds so far

- **Of today's 3,443 people, about 2,418 will still be here in June 2029** (80% range 2,354 to 2,484), before any
  hiring.
- **The simplest rule forecasts best.** Seven rules estimated on July-December 2025 and scored on January-June 2026:
  one exit rate for everyone, raised for people in their first year, misses by 7.3% cell by cell; each cell's own
  rate by 12.7%. A year of history cannot tell a cell's rate from its noise.
- **The range holds for cells, not for the total**: 92% of cells inside their 80% range, the company total outside,
  because more people left in the second half of the year. Written down, not tuned away.
- **About 1,879 hires in three years** to meet the plan, 681 in FY2027 alone (80% range 644 to 719): more than the
  gap, because 22% of hires leave in their first year. FY2027's demand is
  [workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model)'s headcount plan, and every euro is
  priced with its employer-cost rules (copied at a pinned checksum): recruiting and contractor cover cost €25.9M over
  the three years.

- **Retirement is not the risk; the market is.** Pension ages read in the texts (INPS circular 28/2026, the Polish
  pension act, SGB VI, the Spanish LGSS) retire about 4 people in three years from a workforce with a median age of
  34. The tight market is in Germany: 4.8% of posts in administrative and support activities stand vacant, against
  2.0% across the EU (Eurostat jvs_q_r21, to September 2026). Eurostat publishes rates, not times to fill, so the plan
  assumes time to hire grows in proportion: about 4.7 months for Munich's customer service against one month in Spain.

- **Internal mobility is a small lever here, and the report says why.** Each role mapped to its ESCO v1.2.0
  occupation: roles in different departments share under a tenth of their skills word for word, and once the plan
  stops backfilling few cells are left over demand. No moves at a 10% skills overlap; about 16 at 5%, each with the
  essential skills to train (a call centre agent lacks 18 of a sales account manager's 22).
- **Job titles in five languages become ESCO occupations.** The organisation's 48 local titles ("Kundenberater
  (m/w/d)", "Specjalista ds. kadr", "Teleoperador") go through
  [job-search-agent](https://github.com/D0M3N1C0X/job-search-agent)'s multilingual matcher: it names an occupation
  for 36 of the 48, and for 19 it is the one chosen by hand. `python src/titles.py titles.csv` maps any HRIS list the same way, for a person to confirm.
- **Where else to recruit.** For the cells hardest to fill, the outside occupations closest by skills, in the
  country's language: for Munich's customer service, *Online-Kundenberater* (live chat operator) shares 44%.

- **Retention pays where the plan hires, and the plan says where.** Each assumption moved alone through the
  engine: time to hire moves the cost most, the exit rate and demand growth move hires most (over 300 either way).
  A point less attrition saves about 159 hires and €2.3M in recruiting and contractor cost, but 80% of that returns
  as staff kept where demand shrinks: net, it is worth €0.4M in Tech and costs money in Customer Service.

- **About half of the management vacancies can be filled from inside, and the definition of ready decides it.** A
  succession pass over the plan (ready = rated 4 or 5 with two years in the level, 2,000 draws): 55% of the next
  three years' 450 management vacancies are filled by a ready successor in the same site and department; 94% if a
  rating of 3 counts. Directors are the thin layer: 9 of 21 units have no L5 ready today, and developing 17 L5s
  would bring the chance of buying a director under 20% everywhere the layer below allows.

## Plan your own company

The [workforce plan tool](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/) does for any employer what this repository does for
Velatura, in the browser, in English and Italian. Load a staff list (Excel or CSV, one row per person, leavers
included) and go through seven steps:

1. **Data.** The columns are matched, the file is checked, wrong rows are named by number. Only the department is
   required; the page says what each missing column costs the plan.
2. **People.** Turnover is worked out from the company's own leavers, newcomers apart, and tried on its own past: the
   rates known six or twelve months ago against who really left since.
3. **Needs.** How many people each department or site needs: a yearly change, a number, work and output, or a ratio to
   the rest. New sites and teams can be added.
4. **Moves.** Who could move to another site, another country or another job before anyone is hired, what it saves, and
   the rule to check first in Italy, Poland, Germany and Spain.
5. **Plan.** Who is still here (with an 80% range), hires, moves and costs for three to five years.
6. **Scenarios**, up to four side by side.
7. **Documents.** A Word note for the board, an Excel workbook, the list of hires for recruiting, and the plan's first
   year as a file for the [People budget](https://d0m3n1c0x.github.io/workforce-cost-model/simulator/), which prices it
   month by month. The two tools open each other's staff list.

The staff list never leaves the browser: a security policy stops the page from sending anything elsewhere, and the
working file is encrypted with the user's password. No account, no server. The list can be
[loaded once](https://d0m3n1c0x.github.io/staff/) for every HR tool: it waits on the device, locked with a password. The tool has been tried on Velatura and on
invented files, not yet on a real company's.

## What you get

| Deliverable | For | What is in it |
|---|---|---|
| [Report](https://d0m3n1c0x.github.io/strategic-workforce-plan/) | HR and finance leads | Supply, demand, hires and cost, what official sources change, which gaps can be filled from inside, and how far each figure can be trusted. |
| [Workforce plan tool](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/) | any employer with a staff list | Its own plan for three to five years: who stays, who can move, who to hire, what it costs. English and Italian. |
| [Velatura's scenarios](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/velatura/) | the planning meeting | Move exit rates, growth, automation, time to hire and contractor cost; the report's plan follows. |
| [`strategic_workforce_plan.xlsx`](deliverables/strategic_workforce_plan.xlsx) | whoever plans without code | The whole plan in live formulas, cell by cell, with yellow levers; opens in Excel, LibreOffice and Google Sheets. |
| [One-page brief](deliverables/brief.pdf) | the budget meeting | Four decisions (hiring envelope, speed in tight markets, where retention pays, which assumption to challenge first), built from the same CSVs as the report. |

## For the people who will use it

| You are | Start with | Then |
|---|---|---|
| HR director, CFO | [the brief](deliverables/brief.pdf) | Report sections 2 and 6: the hiring envelope and what moves it |
| HR manager with a staff list | [the tool](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/) | Its sample company in one click, then your own file |
| HR business partner | [the playbook](docs/playbook.md) | The [templates](templates/): demand drivers, quarterly review, retention case, in English and Italian |
| Workforce planner, people analytics | [the methodology](docs/methodology.md) | `src/supply.py` (backtest), `src/sensitivity.py`, the Excel model's reconciliation sheet |
| HRIS | [the extract specification](templates/en/hris-extract-specification.md) | The fields the model reads, and the ones it does not want |

## How far you can trust it

- **Tested before it is used:** the supply rule is chosen by a backtest on the organisation's own history, against
  six other rules; its error and its interval's coverage are reported, including where the interval fails.
- **Three engines, one answer:** the Excel model is checked against Python on 750 values and recalculated with
  LibreOffice in CI; the scenario tool's JavaScript reproduces Python on 7,938 values in six scenarios. The expected-
  value engine they share differs from the 2,000 simulations only where it should: the report shows the gap.
- **Linked, not copied by hand:** workforce-cost-model's settings and employer-cost rules are copied at a pinned
  commit and checksum; the employee file is the portfolio's, at its checksum. A changed file stops the build.
- **Sources read at source:** pension ages from INPS, the Polish pension act, SGB VI and the Spanish LGSS; vacancy
  rates from Eurostat's API; skills from ESCO v1.2.0, the same copy job-search-agent uses, pinned to a commit and a
  checksum. Each file says where and when it was read.

- **The tool is checked the same way.** Its rules are written in Python (`src/company_plan.py`), tested on cases worked
  out by hand, and its JavaScript reproduces them on 7,644 values in 26 plans, 24 of them invented companies. A real
  browser goes through every section in CI.

## Limits

- **The tool is simpler than the report.** It has no promotions and two tenure bands, not three: on Velatura it finds
  2,363 people still here in June 2029, against the report's 2,418
  ([why](docs/methodology.md#11-the-company-tool-srccompany_planpy)). Its moves within a site do not look at skills.
- **One year of history.** Exits are known for twelve months only; promotion dates are rebuilt from the months since
  the last one, so promotions are not validated by the backtest.
- **Illustrative drivers.** Demand after FY2027, contractor premium and the skills threshold are settings a client
  would replace with its own; the Eurostat sector for each department is a proxy.
- **Expected costs at today's pay.** No pay reviews, no inflation; hires are not promoted within the plan.

Full report: [reports/plan.md](reports/plan.md).

## How to run it

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python src/run_all.py     # a few seconds, the same numbers every time
pytest
ruff check .
```

<!-- portfolio-map:start · generated from d0m3n1c0x.github.io/map/portfolio.json by tools/map.py; edit there, not here -->
## Part of one system

<a href="https://d0m3n1c0x.github.io/map/#map-strategic-workforce-plan"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://d0m3n1c0x.github.io/map/img/strategic-workforce-plan-dark.svg">
  <img alt="Map of the portfolio with strategic-workforce-plan highlighted: takes from hr-people-analytics, workforce-cost-model, job-search-agent, excel-twin; gives to recruiting-funnel-analytics." src="https://d0m3n1c0x.github.io/map/img/strategic-workforce-plan-light.svg" width="100%">
</picture></a>

**On its own:** A three-year workforce plan: forecasts scored out of time, Eurostat time to fill, ESCO skills for internal moves, an Excel model, and a tool that plans an employer's own staff list.
**In the system:** It tells recruiting how many people to find and how long each post takes, on costs from the cost model and skills shared with the job search agent.

| | |
|---|---|
| **Takes from** | [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics) (employee file) · [workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model) (costs) · [job-search-agent](https://github.com/D0M3N1C0X/job-search-agent) (ESCO skills base) · [excel-twin](https://github.com/D0M3N1C0X/excel-twin) (the check that every Excel figure matches Python) |
| **Gives to** | [recruiting-funnel-analytics](https://github.com/D0M3N1C0X/recruiting-funnel-analytics) (hires and months to fill) |

[See the whole map →](https://d0m3n1c0x.github.io/map/) · every arrow checked against the code
<!-- portfolio-map:end -->

## About

Built by [Domenico Perroni](https://github.com/D0M3N1C0X) with an AI coding assistant; the question, the method and
the checks are mine. Synthetic data, MIT licence. Not advice.
