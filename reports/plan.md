# Strategic workforce plan, FY2027-FY2029

**Employer:** the 4,000-person organisation of [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics) in Milan, Kraków, Munich and Barcelona, the same people as in workforce-cost-model and pay-transparency-readiness-kit.
**Snapshot:** 3,443 people employed on 30 June 2026; history: the twelve months before.
**Data:** synthetic, from the source file at a pinned checksum. Not advice.

## In brief

- **Of today's 3,443 people, about 2,422 will still be here in June 2029** (80% range 2,357 to 2,488), before any hiring: 3,046 after one year, 2,717 after two.
- **The simplest rule forecasts best.** Tested on the second half of FY2026 with rates from the first half, one exit rate for everyone, raised for people in their first months, misses by 7.3% cell by cell; each cell's own rate misses by 12.7%. A year of history is too little to tell a cell's rate from its noise.
- **The range holds for cells, not for the total.** 92% of cells with ten people or more fell inside their 80% range; the company total did not (3,122 against 3,137-3,188): more people left in January-June than the first half's rate implies, and a range built on one half-year cannot see that.
- **To meet the plan the employer hires about 1,875 people in three years** (680 in FY2027, 80% range 643-718), more than the gap, because 22% of hires leave within their first year. Recruiting and contractor cover while vacancies are open cost €28.1M over the three years, with workforce-cost-model's cost per hire and time to hire.

## 1. Supply: who of today's staff is still here

Each person sits in a cell (country, department, level). Each year they leave, are promoted one level in the same department, or stay. Hires are not supply: they are the answer to the gap.

**Which rule.** Each candidate is estimated on July-December 2025 only, then projects the staff of 31 December 2025 to 30 June 2026 and is scored against where those people actually were. The error is the sum of absolute misses over the 144 cells, as a share of the actual headcount.

| Rule | Error by cell | Headcount expected | Actual |
|---|---:|---:|---:|
| Nobody leaves | 9.3% | 3,380 | 3,122 |
| One rate for all | 7.3% | 3,164 | 3,122 |
| Each cell's own rate | 12.7% | 3,170 | 3,122 |
| Cell rate, shrunk | 9.5% | 3,164 | 3,122 |
| Shrunk, with tenure | 9.5% | 3,163 | 3,122 |
| Country and department, with tenure | 7.5% | 3,164 | 3,122 |
| One rate, with tenure | 7.3% | 3,163 | 3,122 |

*The chosen rule, "One rate, with tenure", has the lowest error, level with "One rate for all". Over the twelve months, people in their first six months leave 2.3 times as often as those past a year, those between six and twelve months 1.8 times. Shrinking each cell's rate towards its country and department helps the more it shrinks, all the way to one rate for all:*

| Person-years borrowed from the parent | 0 | 5 | 10 | 20 | 40 | 80 | 160 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Error by cell | 12.7% | 10.9% | 10.2% | 9.5% | 8.8% | 8.3% | 7.9% |

**The projection.** The chosen rule, estimated on all twelve months, run three years from today's staff, 2,000 simulations with the uncertainty of the rates themselves.

| Year to 30 June | Today's staff still here | 80% range | Gone |
|---|---:|---:|---:|
| 2027 | 3,046 | 3,012-3,081 | 397 |
| 2028 | 2,717 | 2,667-2,770 | 726 |
| 2029 | 2,422 | 2,357-2,488 | 1,021 |

| Department | Today | June 2029 | Kept |
|---|---:|---:|---:|
| Customer Service | 996 | 700 | 70% |
| Operations | 851 | 599 | 70% |
| Tech | 546 | 384 | 70% |
| Sales | 434 | 306 | 70% |
| Finance | 334 | 235 | 70% |
| HR | 282 | 199 | 70% |

*Departments keep about the same share because the chosen rule gives everyone the same exit rate: the backtest could not find a difference between departments that beat the noise. Promotions are the one exception to the backtest's choice: it cannot judge them, because the source rebuilds promotion dates from the months since the last one, and the first half-year shows three times the second's rate. One rate for all would push L5 into L6 at L1's pace, so the projection promotes at each level's own rate over the year (L1 33%, L2 11%, L3 9%, L4 10%, L5 6%).*

## 2. Demand, the gap and how to close it

**Demand.** FY2027 is [workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model)'s headcount plan, by department, applied to today's staff: the two repositories plan the same year the same way (its settings are copied at commit bdcfa57 with a pinned checksum). FY2028 and FY2029 follow the business's drivers: work volume, productivity, and automation taking 8% a year off Customer Service's first two levels; HR keeps today's ratio to everyone else. The drivers are illustrative, set in config.py: a client would bring its own.

| Year to 30 June | Demand | Today's staff still here | Gap | Hires | 80% range | Over demand |
|---|---:|---:|---:|---:|---:|---:|
| 2027 | 3,489 | 3,046 | 443 | 680 | 643-718 | 87 |
| 2028 | 3,563 | 2,717 | 846 | 596 | 559-632 | 88 |
| 2029 | 3,639 | 2,422 | 1,217 | 599 | 562-638 | 76 |

*The first year's hires exceed its gap because hires leave too: at the new joiner's rate, 78% of a year's hires are still here after one year, 69% after two, 61% after three. "Over demand" is staff above what a cell needs: expected over the simulations, because supply varies and an extra person in one cell does not fill a gap in another. Most of it sits at L2, where L1's fast promotions arrive faster than L2 needs them.*

| Department | Today | Demand 2029 | Still here 2029 | Hires in three years |
|---|---:|---:|---:|---:|
| Customer Service | 996 | 939 | 700 | 373 |
| Operations | 851 | 868 | 599 | 412 |
| Tech | 546 | 701 | 384 | 466 |
| Sales | 434 | 493 | 306 | 286 |
| Finance | 334 | 341 | 235 | 173 |
| HR | 282 | 298 | 199 | 165 |

**The cost.** Every figure is priced with workforce-cost-model's employer-cost rules on each cell's average pay today, without pay reviews: what the plan costs at today's prices.

| Year to 30 June | People | Recruiting | Contractors while hiring | Staff over demand |
|---|---:|---:|---:|---:|
| 2027 | €199.1M | €2.4M | €7.5M | €6.2M |
| 2028 | €205.7M | €2.1M | €6.8M | €7.4M |
| 2029 | €211.4M | €2.1M | €7.1M | €7.5M |

*Contractors cover each vacancy for workforce-cost-model's time to hire, 2 months, at 1.4 times the loaded cost (illustrative). Moving people between departments instead of hiring, where their skills allow it, is the next section's question.*

## Method and limits

- **One year of history.** The file holds exits only for FY2026, and leavers before it are not in it at all: rates come from twelve months, the backtest from six.
- **Promotions are reconstructed.** The date of the last promotion comes from the months since it; in the source those months are drawn for the whole staff at once, so promotion timing is weaker evidence than exit timing. The promotion rate is the year's average.
- **Hires do not get promoted** in the plan, and they all start on the first day of the year: small simplifications that make the hires needed slightly too low in later years.
- **A constant rate.** The projection carries FY2026's rate forward; the backtest shows that within one year the rate already moved. The range covers chance and the rates' own uncertainty, not a change in the labour market.
