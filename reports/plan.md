# Strategic workforce plan, FY2027-FY2029

**Employer:** the 4,000-person organisation of [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics) in Milan, Kraków, Munich and Barcelona, the same people as in workforce-cost-model and pay-transparency-readiness-kit.
**Snapshot:** 3,443 people employed on 30 June 2026; history: the twelve months before.
**Data:** synthetic, from the source file at a pinned checksum. Not advice.

## In brief

- **Of today's 3,443 people, about 2,429 will still be here in June 2029** (80% range 2,365 to 2,496), before any hiring: 3,047 after one year, 2,721 after two.
- **The simplest rule forecasts best.** Tested on the second half of FY2026 with rates from the first half, one exit rate for everyone, raised for people in their first months, misses by 7.3% cell by cell; each cell's own rate misses by 12.7%. A year of history is too little to tell a cell's rate from its noise.
- **The range holds for cells, not for the total.** 92% of cells with ten people or more fell inside their 80% range; the company total did not (3,122 against 3,137-3,188): more people left in January-June than the first half's rate implies, and a range built on one half-year cannot see that.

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
| 2027 | 3,047 | 3,012-3,082 | 396 |
| 2028 | 2,721 | 2,669-2,774 | 722 |
| 2029 | 2,429 | 2,365-2,496 | 1,014 |

| Department | Today | June 2029 | Kept |
|---|---:|---:|---:|
| Customer Service | 996 | 702 | 71% |
| Operations | 851 | 600 | 71% |
| Tech | 546 | 385 | 71% |
| Sales | 434 | 306 | 71% |
| Finance | 334 | 236 | 71% |
| HR | 282 | 199 | 71% |

*Departments keep about the same share because the chosen rule gives everyone the same rate: the backtest could not find a difference between departments that beat the noise. Retirements and moves between departments come in later sections, from statutory pension ages and from the skills each role shares.*

## Method and limits

- **One year of history.** The file holds exits only for FY2026, and leavers before it are not in it at all: rates come from twelve months, the backtest from six.
- **Promotions are reconstructed.** The date of the last promotion comes from the months since it; in the source those months are drawn for the whole staff at once, so promotion timing is weaker evidence than exit timing. The promotion rate is the year's average.
- **A constant rate.** The projection carries FY2026's rate forward; the backtest shows that within one year the rate already moved. The range covers chance and the rates' own uncertainty, not a change in the labour market.
