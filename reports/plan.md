# Strategic workforce plan, FY2027-FY2029

**Employer:** the 4,000-person organisation of [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics) in Milan, Kraków, Munich and Barcelona, the same people as in workforce-cost-model and pay-transparency-readiness-kit.
**Snapshot:** 3,443 people employed on 30 June 2026; history: the twelve months before.
**Data:** synthetic, from the source file at a pinned checksum. Not advice.

## In brief

- **Of today's 3,443 people, about 2,418 will still be here in June 2029** (80% range 2,354 to 2,484), before any hiring: 3,045 after one year, 2,715 after two.
- **The simplest rule forecasts best.** Tested on the second half of FY2026 with rates from the first half, one exit rate for everyone, raised for people in their first months, misses by 7.3% cell by cell; each cell's own rate misses by 12.7%. A year of history is too little to tell a cell's rate from its noise.
- **The range holds for cells, not for the total.** 92% of cells with ten people or more fell inside their 80% range; the company total did not (3,122 against 3,137-3,188): more people left in January-June than the first half's rate implies, and a range built on one half-year cannot see that.
- **To meet the plan the employer hires about 1,879 people in three years** (681 in FY2027, 80% range 644-719), more than the gap, because 22% of hires leave within their first year. Recruiting and contractor cover while vacancies are open cost €25.9M over the three years, with workforce-cost-model's cost per hire and time to hire.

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
| 2027 | 3,045 | 3,011-3,080 | 398 |
| 2028 | 2,715 | 2,665-2,767 | 728 |
| 2029 | 2,418 | 2,354-2,484 | 1,025 |

| Department | Today | June 2029 | Kept |
|---|---:|---:|---:|
| Customer Service | 996 | 700 | 70% |
| Operations | 851 | 598 | 70% |
| Tech | 546 | 382 | 70% |
| Sales | 434 | 306 | 70% |
| Finance | 334 | 234 | 70% |
| HR | 282 | 198 | 70% |

*Departments keep about the same share because the chosen rule gives everyone the same exit rate: the backtest could not find a difference between departments that beat the noise. Promotions are the one exception to the backtest's choice: it cannot judge them, because the source rebuilds promotion dates from the months since the last one, and the first half-year shows three times the second's rate. One rate for all would push L5 into L6 at L1's pace, so the projection promotes at each level's own rate over the year (L1 33%, L2 11%, L3 9%, L4 10%, L5 6%).*

## 2. Demand, the gap and how to close it

**Demand.** FY2027 is [workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model)'s headcount plan, by department, applied to today's staff: the two repositories plan the same year the same way (its settings are copied at commit bdcfa57 with a pinned checksum). FY2028 and FY2029 follow the business's drivers: work volume, productivity, and automation taking 8% a year off Customer Service's first two levels; HR keeps today's ratio to everyone else. The drivers are illustrative, set in config.py: a client would bring its own.

| Year to 30 June | Demand | Today's staff still here | Gap | Hires | 80% range | Over demand |
|---|---:|---:|---:|---:|---:|---:|
| 2027 | 3,489 | 3,045 | 444 | 681 | 644-719 | 87 |
| 2028 | 3,563 | 2,715 | 848 | 597 | 559-633 | 87 |
| 2029 | 3,639 | 2,418 | 1,221 | 601 | 564-639 | 75 |

*The first year's hires exceed its gap because hires leave too: at the new joiner's rate, 78% of a year's hires are still here after one year, 69% after two, 61% after three. "Over demand" is staff above what a cell needs: expected over the simulations, because supply varies and an extra person in one cell does not fill a gap in another. Most of it sits at L2, where L1's fast promotions arrive faster than L2 needs them.*

| Department | Today | Demand 2029 | Still here 2029 | Hires in three years |
|---|---:|---:|---:|---:|
| Customer Service | 996 | 939 | 700 | 373 |
| Operations | 851 | 868 | 598 | 412 |
| Tech | 546 | 701 | 382 | 468 |
| Sales | 434 | 493 | 306 | 286 |
| Finance | 334 | 341 | 234 | 174 |
| HR | 282 | 298 | 198 | 166 |

**The cost.** Every figure is priced with workforce-cost-model's employer-cost rules on each cell's average pay today, without pay reviews: what the plan costs at today's prices.

| Year to 30 June | People | Recruiting | Contractors while hiring | Staff over demand |
|---|---:|---:|---:|---:|
| 2027 | €199.1M | €2.4M | €6.8M | €6.2M |
| 2028 | €205.6M | €2.1M | €6.1M | €7.3M |
| 2029 | €211.3M | €2.1M | €6.4M | €7.4M |

*Contractors cover each vacancy for as long as it takes to fill, at 1.4 times the loaded cost (illustrative): workforce-cost-model's 2 months, scaled by how tight each market is (section 3).*

## 3. What official sources change

**Pension ages, read in the texts.** Each person still here retires in the year they reach their statutory age:

| Country | Statutory age | Source |
|---|---|---|
| Italy | 67 in 2026, 67 and 1 month in 2027, 67 and 3 months from 2028 | INPS circular 28 of 16 March 2026, on the 2026 budget law |
| Poland | 60 for women, 65 for men | Pension act, art. 24(1), consolidated text Dz.U. 2026 poz. 1533 |
| Germany | 66 and 2 months (born 1959) rising to 66 and 10 months (1963); 67 from 1964 | SGB VI § 235(2); § 35 for 1964 on |
| Spain | 66 and 10 months in 2026, 67 from 2027; 65 with 38 years 6 months of contributions | LGSS, seventh transitional provision |

*This workforce is young (median age 34): 5 people reach their pension age within the plan, and about 3.9 of them are expected to still be here to retire; 7 if every Spaniard aged 62 or more had a long career. In ten years it is 45, 21 of them Polish women, whose pension age is five years lower. Retirement is not this plan's risk; the labour market is.*

**How tight each market is.** Eurostat's job vacancy rate (jvs_q_r21, NACE Rev. 2.1, the four quarters to September 2026) for the sector closest to each department's work, against the EU's rate for all activities, scales workforce-cost-model's two-month time to hire:

| Months to fill | IT | PL | DE | ES |
|---|---:|---:|---:|---:|
| Customer Service | 1.4 | 1.0 | 4.7 | 1.0 |
| Operations | 1.2 | 1.3 | 2.4 | 1.0 |
| Tech | 1.7 | 1.4 | 3.1 | 1.0 |
| Sales | 1.4 | 1.0 | 2.2 | 1.0 |
| Finance | 1.6 | 1.0 | 2.2 | 1.0 |
| HR | 2.0 | 1.0 | 2.4 | 1.0 |

*Munich's customer service market is the tightest: 4.8% of posts in administrative and support activities stand vacant in Germany, against 2.0% across all EU activities. In Spain, and in most Polish sectors, the rates would put time to hire under a month, so the floor of one month applies. The sector is a proxy: a department hires from more than one. Italy has no published rate for finance, so its all-activity rate stands in.*

## 4. Skills: which gaps can be filled from inside

**Roles as ESCO sees them.** Each department and seniority band is mapped to an occupation of ESCO, the EU's classification of skills and occupations (REST API, read on 2026-11-30), with the essential and optional skills ESCO lists for it:

| Department | L1-L3 | L4-L6 |
|---|---|---|
| Customer Service | call centre agent | contact centre supervisor |
| Operations | back office specialist | logistics and distribution manager |
| Tech | ICT application developer | software architect |
| Sales | sales account manager | sales manager |
| Finance | accounting assistant | financial manager |
| HR | human resources officer | human resources manager |

**How close the roles are.** The share of skills two roles have in common (optional skills count half) is low across functions: the highest between different roles is 38%, tech junior and tech senior. A call centre agent shares 9.6% with a sales account manager (adapt to changing situations, characteristics of products, characteristics of services, perform data analysis), 1% with a back office specialist. ESCO lists specific skills, and two roles share few of them word for word: the index is a floor on how transferable people are.

**Moves the plan allows.** A person moves from a cell over demand to a cell hiring when the two roles share at least 10% of their skills, in the same country and at the same level; retraining takes up to 6 months, less the closer the roles. Over three years that is about 6 people, a net €0.4M after retraining: the plan stops backfilling first, so few cells are left over demand once the year's hires are netted against them. The answer depends on the threshold:

| Skills shared at least | People moved in three years | Routes | Net saving |
|---|---:|---:|---:|
| 5.0% | 16 | 5 | €1.0M |
| 7.5% | 13 | 3 | €0.7M |
| 10.0% | 6 | 2 | €0.4M |
| 12.5% | 0 | 0 | €0.0M |
| 15.0% | 0 | 0 | €0.0M |

*A call centre agent and a sales account manager share 9.6%, just under the line: whether automation's freed first line becomes the sales team's junior hires is a decision about training, and the table says what it is worth. Mobility here is a small lever because the plan already avoids surplus; it grows with a plan that cuts demand faster than people leave.*

## 5. Three engines, and what uncertainty costs

The figures above come from 2,000 simulations. The [Excel model](../deliverables/strategic_workforce_plan.xlsx) and the [scenario tool](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/) follow expected numbers with the same rules, written once in Python (src/engine.py), once in formulas and once in JavaScript: the workbook is checked against Python on 750 values and recalculated by LibreOffice in CI, the tool on every value of six scenarios.

| Year to 30 June | Still here, simulated | Still here, expected | Hires, simulated | Hires, expected |
|---|---:|---:|---:|---:|
| 2027 | 3,045 | 3,045 | 681 | 620 |
| 2028 | 2,715 | 2,715 | 597 | 575 |
| 2029 | 2,418 | 2,418 | 601 | 599 |

*Supply agrees to about one person. Hires do not: in FY2027 the simulations need 61 more than the expected plan. That is the cost of uncertainty: in some draws a team loses more people than expected and must hire, in others it loses fewer, and the spare person in one team cannot fill a gap in another. A plan built on averages under-hires; the report's figures include the difference.*

## Method and limits

- **One year of history.** The file holds exits only for FY2026, and leavers before it are not in it at all: rates come from twelve months, the backtest from six.
- **Promotions are reconstructed.** The date of the last promotion comes from the months since it; in the source those months are drawn for the whole staff at once, so promotion timing is weaker evidence than exit timing. The promotion rate is the year's average.
- **Hires do not get promoted** in the plan, and they all start on the first day of the year: small simplifications that make the hires needed slightly too low in later years.
- **A constant rate.** The projection carries FY2026's rate forward; the backtest shows that within one year the rate already moved. The range covers chance and the rates' own uncertainty, not a change in the labour market.
