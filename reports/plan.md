# Strategic workforce plan, FY2027-FY2029

**Employer:** the 4,000-person organisation of [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics) in Milan, Kraków, Munich and Barcelona, the same people as in workforce-cost-model and pay-transparency-readiness-kit.
**Snapshot:** 3,443 people employed on 30 June 2026; history: the twelve months before.
**Data:** synthetic, from the source file at a pinned checksum. Not advice.

## In brief

- **Of today's 3,443 people, about 2,418 will still be here in June 2029** (80% range 2,354 to 2,484), before any hiring: 3,045 after one year, 2,715 after two.
- **The simplest rule forecasts best.** Tested on the second half of FY2026 with rates from the first half, one exit rate for everyone, raised for people in their first months, misses by 7.3% cell by cell; each cell's own rate misses by 12.7%. A year of history is too little to tell a cell's rate from its noise.
- **The range holds for cells, not for the total.** 92% of cells with ten people or more fell inside their 80% range; the company total did not (3,122 against 3,137-3,188): more people left in January-June than the first half's rate implies, and a range built on one half-year cannot see that.
- **To meet the plan the employer hires about 1,879 people in three years** (681 in FY2027, 80% range 644-719), more than the gap, because 22% of hires leave within their first year. Recruiting and contractor cover while vacancies are open cost €25.9M over the three years, with workforce-cost-model's cost per hire and time to hire.
- **About 55% of management vacancies can be filled from inside, and the definition of ready decides it** (94% if a rating of 3 counts). Directors are the thin layer: 9 of 21 sites and departments have no L5 ready today (section 7).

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

**How tight each market is.** Eurostat's job vacancy rate (jvs_q_r21, NACE Rev. 2.1, the four quarters to September 2026) for the sector closest to each department's work, against the EU's rate for all activities, scales workforce-cost-model's two-month time to hire in proportion. Eurostat publishes vacancy rates, not times to fill: the months below are this plan's assumption, set from national rates, not a measurement:

| Months to fill | IT | PL | DE | ES |
|---|---:|---:|---:|---:|
| Customer Service | 1.4 | 1.0 | 4.7 | 1.0 |
| Operations | 1.2 | 1.3 | 2.4 | 1.0 |
| Tech | 1.7 | 1.4 | 3.1 | 1.0 |
| Sales | 1.4 | 1.0 | 2.2 | 1.0 |
| Finance | 1.6 | 1.0 | 2.2 | 1.0 |
| HR | 2.0 | 1.0 | 2.4 | 1.0 |

*Munich's customer service market is the tightest: 4.8% of posts in administrative and support activities stand vacant in Germany, against 2.0% across all EU activities. In Spain, and in most Polish sectors, the rates would put time to hire under a month, so the floor of one month applies. The sector is a proxy: a department hires from more than one. Italy has no published rate for finance, so its all-activity rate stands in.*

## 4. Skills: which gaps can be filled from inside, and from where outside

**Roles as ESCO sees them.** Each department and seniority band is mapped to an occupation of ESCO v1.2.0, the EU's classification of skills and occupations, with the essential and optional skills ESCO lists for it. The data is [job-search-agent](https://github.com/D0M3N1C0X/job-search-agent)'s copy of ESCO (3,039 occupations, 13,492 skills, read from the ESCO API on 2026-12-08), so the portfolio reads one version:

| Department | L1-L3 | L4-L6 |
|---|---|---|
| Customer Service | call centre agent | contact centre supervisor |
| Operations | back office specialist | logistics and distribution manager |
| Tech | ICT application developer | software architect |
| Sales | sales account manager | sales manager |
| Finance | accounting assistant | financial manager |
| HR | human resources officer | human resources manager |

**From job titles to ESCO, in five languages.** An HRIS holds titles, not ESCO codes. The organisation's 48 local titles, one per country, department and band ("Kundenberater (m/w/d)", "Specjalista ds. kadr", "Teleoperador"), go through job-search-agent's matcher, which reads ESCO's names in Italian, Polish, German, Spanish and English. It names an occupation for 36 of them; for the other 12 it can only guess from rarer words. Of the 36 it names, 19 are the occupation chosen by hand above and 8 are close to it ("Desarrollador de software" reads as a software developer, the plan uses ICT application developer): the matcher proposes, someone who knows the work confirms. `python src/titles.py titles.csv` does the same for any list of titles.

| Country | Titles | Named | Same as chosen | Close | Guessed |
|---|---:|---:|---:|---:|---:|
| Milan | 12 | 8 | 5 | 2 | 4 |
| Kraków | 12 | 9 | 3 | 3 | 3 |
| Munich | 12 | 9 | 6 | 2 | 3 |
| Barcelona | 12 | 10 | 6 | 2 | 2 |

**How close the roles are.** The share of skills two roles have in common (optional skills count half) is low across functions: the highest between different departments is 9.9%, finance senior and HR senior. A call centre agent shares 9.4% with a sales account manager (adapt to changing situations, characteristics of products, characteristics of services, perform data analysis), 1% with a back office specialist. ESCO lists specific skills, and two roles share few of them word for word: the index is a floor on how transferable people are.

**Moves the plan allows.** A person moves from a cell over demand to a cell hiring when the two roles share at least 10% of their skills, in the same country and at the same level; retraining takes up to 6 months, in proportion to the share of the new role's essential skills the old one lacks. At that line no route is open: no two roles in different departments share that much. The plan stops backfilling first, so few cells are left over demand once the year's hires are netted against them. The answer depends on the threshold:

| Skills shared at least | People moved in three years | Routes | Net saving |
|---|---:|---:|---:|
| 5.0% | 16 | 5 | €1.0M |
| 7.5% | 13 | 3 | €0.7M |
| 10.0% | 0 | 0 | €0.0M |
| 12.5% | 0 | 0 | €0.0M |
| 15.0% | 0 | 0 | €0.0M |

**What each move takes.** The routes open at 5%, with the new role's essential skills the old one does not list at all. This is the training plan a move needs, and what the months of retraining are counted from:

| From | To | Band | Shared | Essential skills to train | Months | For example |
|---|---|---|---:|---:|---:|---|
| Customer Service | Sales | junior | 9.4% | 18 of 22 | 4.9 | apply company policies, build business relationships, company policies |
| Finance | HR | senior | 9.9% | 25 of 27 | 5.6 | apply company policies, build trust, comply with legal regulations |
| Finance | Sales | senior | 6.4% | 25 of 42 | 3.6 | analyse consumer buying trends, analyse customer service surveys, analyse work-related written reports |
| HR | Finance | senior | 9.9% | 11 of 13 | 5.1 | advise on financial matters, analyse business plans, analyse financial performance of a company |
| Sales | Finance | senior | 6.4% | 11 of 13 | 5.1 | advise on financial matters, analyse financial performance of a company, analyse market financial trends |

*A call centre agent and a sales account manager share 9.4%, just under the line: whether automation's freed first line becomes the sales team's junior hires is a decision about training, and the tables say what it takes and what it is worth. Mobility here is a small lever because the plan already avoids surplus; it grows with a plan that cuts demand faster than people leave.*

**Where else to look.** Where the plan hires most into the slowest markets (FY2027 hires times months to fill a post), the ESCO occupations outside the organisation whose skills are closest to the role: people to recruit beyond the usual title, or to retrain. They are named as ESCO names them in the country's language, the words a job advert there would use.

*Munich, customer service (L1-L3): 31 hires in FY2027, 4.7 months to fill a post.*

| Occupation | In English | Skills shared |
|---|---|---:|
| Online-Kundenberater | live chat operator | 44% |
| IT-Helpdesk-Manager | ICT help desk agent | 26% |
| Kfz-Leasingberater | car leasing agent | 26% |
| Kundenbetreuer | customer service representative | 20% |
| Call-Center-Trainer | call centre supervisor | 20% |

*Munich, tech (L1-L3): 32 hires in FY2027, 3.1 months to fill a post.*

| Occupation | In English | Skills shared |
|---|---|---:|
| Softwareentwickler | software developer | 68% |
| Softwareentwickler Industrielle Mobilgeräte | industrial mobile devices software developer | 65% |
| IT-Systementwickler | ICT system developer | 61% |
| Game-Programmierer | digital games developer | 60% |
| IT-Anwendungskonfigurator | ICT application configurator | 58% |

*Milan, tech (L1-L3): 50 hires in FY2027, 1.7 months to fill a post.*

| Occupation | In English | Skills shared |
|---|---|---:|
| sviluppatore di software | software developer | 68% |
| sviluppatore di software per dispositivi mobili industriali | industrial mobile devices software developer | 65% |
| sviluppatore di sistemi TIC | ICT system developer | 61% |
| sviluppatore di giochi digitali | digital games developer | 60% |
| configuratore di applicazioni informatiche | ICT application configurator | 58% |

## 5. Three engines, and what uncertainty costs

The figures above come from 2,000 simulations. The [Excel model](../deliverables/strategic_workforce_plan.xlsx) and the [scenario page](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/velatura/) follow expected numbers with the same rules, written once in Python (src/engine.py), once in formulas and once in JavaScript: the workbook is checked against Python on 750 values and recalculated by LibreOffice in CI, the tool on every value of six scenarios.

| Year to 30 June | Still here, simulated | Still here, expected | Hires, simulated | Hires, expected |
|---|---:|---:|---:|---:|
| 2027 | 3,045 | 3,045 | 681 | 620 |
| 2028 | 2,715 | 2,715 | 597 | 575 |
| 2029 | 2,418 | 2,418 | 601 | 599 |

*Supply agrees to about one person. Hires do not: in FY2027 the simulations need 61 more than the expected plan. That is the cost of uncertainty: in some draws a team loses more people than expected and must hire, in others it loses fewer, and the spare person in one team cannot fill a gap in another. A plan built on averages under-hires; the report's figures include the difference.*

## 6. What moves the plan, and what a point of attrition is worth

Each of the plan's five settings moved alone to a plausible low and high, the others held at the base, through the expected-value engine of section 5 (base: 1,794 hires and €24.0M of recruiting and contractor cover in three years). Sorted by how far each moves the cost of closing the gap:

| Assumption | Low / high | Hires, low | Hires, high | Cost, low | Cost, high |
|---|---|---:|---:|---:|---:|
| Time to hire | 0.70 / 1.50 times the base | 0 | 0 | -€5.3M | +€8.8M |
| Demand growth after FY2027 | 0.00 / 2.00 times the base | -323 | +348 | -€5.0M | +€5.5M |
| Exit rate | 0.81 / 1.19 times the base | -316 | +351 | -€4.6M | +€5.2M |
| Contractor premium | 1.2 / 1.6 times the loaded cost | 0 | 0 | -€2.5M | +€2.5M |
| Automation in Customer Service's first line | 0% / 16% a year | +125 | -79 | +€1.6M | -€0.9M |

*The exit rate's range is the backtest's own: in January-June 2026 19% more people left than July-December's rate implied, so the rate is moved that far either way. The other ranges are illustrative. Time to hire moves the cost most and no hires at all: it prices the same vacancies for longer. Of the levers that change how many people to hire, the exit rate and growth are level (316 to 351 hires either way), and the exit rate is the one HR can move.*

**A point of attrition.** The chosen rule's yearly exit probability is 11.5%. Lower by one, two or three points, over the three years:

| Yearly exit probability | Hires saved | Recruiting and contractors saved | Cost of staff over demand | Net |
|---|---:|---:|---:|---:|
| 11.5% to 10.5% | 159 | €2.3M | +€1.9M | +€0.5M |
| 11.5% to 9.5% | 305 | €4.5M | +€4.3M | +€0.2M |
| 11.5% to 8.5% | 442 | €6.4M | +€7.1M | -€0.6M |

*A point saves about 159 hires and €2.3M, but 80% of that comes back as staff over demand: demand is fixed cell by cell, and people who stay where the plan shrinks (Customer Service's automated first line) or where promotions arrive faster than posts (L2, L5-L6) are people the plan no longer needs there. From 3 points on, a company-wide cut costs more than it saves. Where it pays depends on the department:*

| Department | Hires saved | Recruiting and contractors saved | Cost of staff over demand | Net |
|---|---:|---:|---:|---:|
| Customer Service | 40 | €0.6M | +€0.8M | -€0.2M |
| Operations | 38 | €0.5M | +€0.4M | +€0.1M |
| Tech | 32 | €0.6M | +€0.2M | +€0.4M |
| Sales | 22 | €0.3M | +€0.1M | +€0.1M |
| Finance | 15 | €0.2M | +€0.2M | €0.0M |
| HR | 12 | €0.2M | +€0.2M | €0.0M |

*Retention money belongs where the plan hires: in Tech a point is worth a net €0.4M over three years, in Customer Service it costs €0.2M. The figures count only recruiting and contractor cover, not the output lost while a new hire learns the job, so they are a floor for what retention is worth; and they assume staff over demand are carried, not redeployed (section 4 says how far mobility helps).*

## 7. Leadership bench: can the organisation fill its own management posts?

The engine above promotes people at each level's historical rate and buys the rest. A succession review asks it the other way round: when a management post (L4 to L6) falls vacant, is someone ready one level below, in the same site and department? *Ready* here means rated 4 or 5 and at least two years in the level; people rated 4 or 5 with less time become ready when they reach two years. Posts follow the plan's demand, people leave at its exit rate, and vacancies are filled from the top down, ready successors first, 2,000 times.

| Level | Posts today | Ready now below | Ready within three years | Vacancies in three years | Filled from inside | Bought outside | From inside, if rated 3 counts |
|---|---:|---:|---:|---:|---:|---:|---:|
| L4 | 447 | 82 | 124 | 283 | 149 (53%) | 134 | 94% |
| L5 | 247 | 55 | 80 | 133 | 76 (57%) | 57 | 95% |
| L6 | 79 | 24 | 51 | 34 | 22 (63%) | 13 | 91% |

**About 55% of the 450 management vacancies of the next three years can be filled from inside; 204 have to be bought.** The answer rests on the definition of ready more than on anything else in this plan: if a rating of 3 with two years in the level is enough, 94% are filled from inside. Which one the organisation uses is a decision to take before the plan, not a detail of it.

**Directors are the thin layer.** Of the 21 sites and departments with director (L6) posts, 9 have no L5 ready today, and in 13 the chance of having to buy a director in three years is 20% or more:

| Site and department | Director posts | L5s | Ready now | Chance of buying a director | Ready L5s to bring it under 20% |
|---|---:|---:|---:|---:|---|
| Munich, tech | 3 | 4 | 0 | 100% | 4 more |
| Barcelona, sales | 5 | 2 | 1 | 90% | not reachable: 2 L5s for 6 director posts |
| Kraków, sales | 4 | 3 | 1 | 84% | not reachable: 3 L5s for 5 director posts |
| Milan, finance | 4 | 6 | 0 | 67% | 2 more |
| Munich, sales | 2 | 4 | 0 | 56% | 2 more |
| Barcelona, operations | 3 | 7 | 0 | 54% | 2 more |
| Kraków, tech | 5 | 19 | 2 | 35% | 1 more |
| Barcelona, customer service | 3 | 8 | 0 | 35% | 1 more |
| Munich, finance | 1 | 3 | 0 | 32% | 1 more |
| Munich, operations | 5 | 14 | 1 | 29% | 1 more |
| Barcelona, finance | 1 | 3 | 0 | 29% | 1 more |
| Milan, customer service | 9 | 19 | 4 | 27% | 1 more |
| Kraków, finance | 1 | 12 | 0 | 26% | 1 more |

*Developing 17 of today's L5s to ready-now across these units brings each under 20%; where the layer below is too thin for that, the director is bought or the successor comes from another site or department, which this review does not model. Each post filled from inside moves the vacancy a level down, where contractor cover costs less: €1.3M over three years at the plan's premium and time to hire, before what an insider's shorter learning curve is worth.*

*Women's share (L4: 38% of posts, 44% of the ready successors; L5: 34% of posts, 35% of the ready successors; L6: 30% of posts, 46% of the ready successors). Filling from the bench would hold or raise women's share of management at every level; [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics) shows where promotion decisions, not the bench, can still undo it. The readiness rule, the seed (2030) and every assumption are in `src/bench.py`; the figures by unit in [bench.csv](bench.csv) and [bench_targets.csv](bench_targets.csv).*

## Method and limits

- **One year of history.** The file holds exits only for FY2026, and leavers before it are not in it at all: rates come from twelve months, the backtest from six.
- **Promotions are reconstructed.** The date of the last promotion comes from the months since it; in the source those months are drawn for the whole staff at once, so promotion timing is weaker evidence than exit timing. The promotion rate is the year's average.
- **Hires do not get promoted** in the plan, and they all start on the first day of the year: small simplifications that make the hires needed slightly too low in later years.
- **A constant rate.** The projection carries FY2026's rate forward; the backtest shows that within one year the rate already moved. The range covers chance and the rates' own uncertainty, not a change in the labour market.
