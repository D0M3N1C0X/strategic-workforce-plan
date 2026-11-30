# Strategic workforce plan

**How many of today's people will the organisation still have in three years, where are the gaps, and how does it
close them?** A strategic workforce plan for the 4,000-person employer the rest of this portfolio analyses, in
Milan, Kraków, Munich and Barcelona: the same people as in
[hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics),
[workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model) and
[pay-transparency-readiness-kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit).

> Work in progress, built one block at a time. Done: **supply**, **demand and the gap**, **official sources**, **skills and
> internal mobility**. Next: an Excel model, a browser tool and the presentation.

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
  34. Eurostat's job vacancy rates (jvs_q_r21, to September 2026) put Munich's customer service at 4.7 months to fill
  a post, against one month in Spain.

- **Internal mobility is a small lever here, and the report says why.** Each role mapped to its ESCO occupation:
  roles in different functions share at most a tenth of their skills word for word, and once the plan stops
  backfilling few cells are left over demand. About 6 moves in three years at a 10% skills overlap, 16 at 5%.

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
