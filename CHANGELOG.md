# Changelog

What changes in each version. Format [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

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
