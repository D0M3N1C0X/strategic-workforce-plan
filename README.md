# Strategic workforce plan

**How many of today's people will the organisation still have in three years, where are the gaps, and how does it
close them?** A strategic workforce plan for the 4,000-person employer the rest of this portfolio analyses, in
Milan, Kraków, Munich and Barcelona: the same people as in
[hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics),
[workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model) and
[pay-transparency-readiness-kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit).

> Work in progress, built one block at a time. Done: **supply**, **demand and the gap**. Next: retirements and labour
> shortages from official sources; skills from ESCO and internal mobility; an Excel model and a browser tool.

## What it finds so far

- **Of today's 3,443 people, about 2,422 will still be here in June 2029** (80% range 2,357 to 2,488), before any
  hiring.
- **The simplest rule forecasts best.** Seven rules estimated on July-December 2025 and scored on January-June 2026:
  one exit rate for everyone, raised for people in their first year, misses by 7.3% cell by cell; each cell's own
  rate by 12.7%. A year of history cannot tell a cell's rate from its noise.
- **The range holds for cells, not for the total**: 92% of cells inside their 80% range, the company total outside,
  because more people left in the second half of the year. Written down, not tuned away.
- **About 1,875 hires in three years** to meet the plan, 680 in FY2027 alone (80% range 643 to 718): more than the
  gap, because 22% of hires leave in their first year. FY2027's demand is
  [workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model)'s headcount plan, and every euro is
  priced with its employer-cost rules (copied at a pinned checksum): recruiting and contractor cover cost €28.1M over
  the three years.

Full report: [reports/plan.md](reports/plan.md).

## How to run it

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python src/run_all.py     # a few seconds, the same numbers every time
pytest
ruff check .
```

## About

Built by [Domenico Perroni](https://github.com/D0M3N1C0X) with an AI coding assistant; the question, the method and
the checks are mine. Synthetic data, MIT licence. Not advice.
