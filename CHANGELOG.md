# Changelog

What changes in each version. Format [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- **The company at a glance** on [the shared staff list's page](https://d0m3n1c0x.github.io/staff/) takes its people still here in three years from this tool:
  `web/summary.js` reads the list and sets the defaults for both, and a browser test checks that the two say the same.
- **One staff list for every HR tool**: load it here or on [its own page](https://d0m3n1c0x.github.io/staff/), keep it on the device locked
  with a password, and the budget, workforce plan and pay gap tools find it. It is deleted after 90 days.

### Changed

- **Files are read by the same code in every HR tool** ([design/](https://github.com/D0M3N1C0X/d0m3n1c0x.github.io/tree/main/design)): figures, dates, women and men, countries. CI
  checks that the copy here is the original.

### Fixed

- `0.8` in a file with decimal commas was read as 8, and `1539.70` as 153,970. Each column is now read on its own marks.
- In Spanish files `M` (mujer) and `H` (hombre) were both read as men. The letters beside a letter now say what it means.
- The tool no longer scrolls with an animation when the system asks for less motion.

## [2.0.0] - 2026-12-24

A major version because `/tool/` now opens a different tool.

### Added

- **A workforce plan for any employer** ([tool](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/)): load a staff
  list and get, in seven steps, turnover from the company's own leavers with a test on its own past, needs by site,
  department and level, moves between sites and jobs before hiring, hires and costs for three to five years, up to four
  scenarios, and documents in Word, Excel and CSV. English and Italian. The file stays in the browser.
- **Moves between sites**, with what they save and the main rule on transfers in Italy, Poland, Germany and Spain.
- **A bridge to the People budget** of workforce-cost-model: each tool opens the other's staff list, and the plan's
  first year becomes a budget file. Pay rules are its own files, at a pinned commit and checksum.
- `src/company_plan.py`, the tool's reference in Python, with cases worked out by hand; `tests/js/check_plan.mjs`, its
  JavaScript against Python in 26 plans; browser tests in CI; methodology section 11.

### Changed

- The scenario page of the report moved from `/tool/` to `/tool/velatura/`. No figure of the report changes.

## [1.0.0] - 2026-12-21

### Added

- **Broken links on the site**: the report linked `bench.csv` and `bench_targets.csv`, which was never published with it. `tools/check_site.py` now stops a
  publication with a link that leads nowhere.
- **For contributors and first-time readers**: a status line in the README that says how far the project has been
  tested, [CONTRIBUTING.md](CONTRIBUTING.md), issue forms and a pull request template.
- **Leadership bench** (`src/bench.py`, report section 7, methodology section 10): can the organisation fill its own
  management posts? Vacancies at L4-L6 follow the plan's demand and exit rate and are filled from the top down by
  ready successors in the same site and department, 2,000 draws with their own seed (2030), so no earlier figure
  moves. 55% of the 450 management vacancies are filled from inside on a strict reading of ready, 94% on a loose one;
  9 of 21 units with director posts have no L5 ready today; bench targets per unit (`bench_targets.csv`) and the
  contractor cover saved (€1.3M). Playbook question and pitfall.
- **What moves the plan** (`src/sensitivity.py`, report section 6): each of the five settings moved alone through
  the expected-value engine, sorted by its effect on the cost of closing the gap; the exit rate's range is the swing
  the backtest saw within one year. The value of one, two and three points less attrition, net of the staff over
  demand it creates, company-wide and by department. CSVs: `sensitivity.csv`, `retention_value.csv`,
  `retention_by_department.csv`.
- **One-page brief** for the budget meeting (`src/build_brief.py`, `deliverables/brief.pdf`), rendered by
  `tools/render_brief.py`, which refuses more than one page; tests check the PDF matches the HTML and the figures
  match the report.
- **Methodology and playbook** (`docs/`), and **templates** in English and Italian (`templates/`): HRIS extract
  specification, demand driver worksheet, quarterly plan review, retention investment case.

- **Three engines** for the plan in expected values: `src/engine.py`, the Excel model
  (`deliverables/strategic_workforce_plan.xlsx`, 750 values reconciled, recalculated by LibreOffice in CI) and the
  scenario tool (`web/`, its JavaScript checked on 7,938 values in six scenarios); report section 5 on the cost of
  uncertainty; report as HTML; GitHub Pages; cover.

- **Skills and internal mobility** (`src/skills.py`, `src/fetch_esco.py`): each department and band mapped to an
  ESCO occupation with its essential and optional skills (ESCO REST API, 30 November 2026); weighted Jaccard
  similarity; moves from cells over demand to cells hiring in the same country and level above a skills threshold,
  priced against the hire they avoid and the retraining they need; sensitivity to the threshold.

- **Official sources** (`src/sources.py`, `data/sources/`): statutory pension ages read in the texts (INPS circular
  28/2026, Polish pension act art. 24 in the consolidated text of November 2026, SGB VI § 235, LGSS seventh
  transitional provision), applied in the supply projection; Eurostat job vacancy rates (jvs_q_r21, NACE Rev. 2.1,
  the four quarters to September 2026) scale the time to hire, and so the contractor cover, by country and
  department. `src/fetch_eurostat.py` splits fetching from parsing; the tests parse a captured payload offline.

- **Demand and the gap** (`src/demand.py`): FY2027 demand is workforce-cost-model's headcount plan, FY2028-FY2029
  the business's drivers (volume, productivity, Customer Service automation, HR ratio); hires solved year by year
  against the survivors of earlier hires, with a range from the supply simulations; recruiting, contractor cover and
  staff over demand priced with workforce-cost-model's employer-cost rules, copied at a pinned checksum
  (`src/wcm.py`).
- **Promotions by level** in the projection: the backtest cannot judge promotions (the source rebuilds their dates),
  and one rate for all pushed L5 into L6 at L1's pace.

- **Supply** (`src/supply.py`): today's 3,443 people projected over FY2027-FY2029 with a Markov model (exit,
  promotion, stay), rates from FY2026, tenure bands for new joiners, the rates' own uncertainty in the range.
- **Backtest:** seven candidate rules estimated on July-December 2025 and scored on January-June 2026; the chosen
  rule is the one that wins (one exit rate with tenure); interval coverage checked on cells and on the total.

[2.0.0]: https://github.com/D0M3N1C0X/strategic-workforce-plan/releases/tag/v2.0.0
[1.0.0]: https://github.com/D0M3N1C0X/strategic-workforce-plan/releases/tag/v1.0.0
