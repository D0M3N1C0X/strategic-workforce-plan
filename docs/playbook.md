# Playbook: from a workforce plan to decisions, and back again every quarter

For the HR business partner, workforce planner or people analytics lead who owns the plan. It turns the report into
a yearly calendar, says who decides what with each result, and lists the mistakes that make a workforce plan a
document nobody uses. The reasoning behind each method is in [methodology.md](methodology.md); the forms are in
[templates/](../templates/).

## The cycle

| When | Step | Owner | Output |
|---|---|---|---|
| 10 weeks before budget | [HRIS extract](../templates/en/hris-extract-specification.md): staff, exits, promotions, hire and birth dates | HRIS | A file at a checksum, minimised to what the model needs |
| 8 weeks before | Re-run the backtest on the latest half-year; keep or change the supply rule | People analytics | The rule, its error, its interval's coverage |
| 6 weeks before | [Demand drivers](../templates/en/demand-driver-worksheet.md) from each business head, with evidence | Finance + business heads | Volume, productivity and automation by department, each with an owner |
| 4 weeks before | Run the plan; read section 6 first: which assumption moves it most | People analytics | Plan, ranges, the order in which to challenge assumptions |
| Budget meeting | Hires, cost, where retention pays; [Velatura's scenarios](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/velatura/) or your own plan on screen | HR director + CFO | Approved hiring envelope by department; a retention budget aimed where it pays |
| Every quarter | [Plan review](../templates/en/quarterly-plan-review.md): actual against forecast, levers re-estimated | HRBPs + people analytics | A record of what was right, what moved, what changes |

## Reading the results

| Result | What it means | Do |
|---|---|---|
| 2,418 of 3,443 still here in June 2029 (80% range 2,354-2,484) | The range covers chance and the rates' uncertainty, not a market shift | Quote the range; check it every quarter against actual exits |
| One rate for all beats each cell's own rate | A year of history cannot see real differences between cells | Do not set department targets from one year's turnover by department |
| 1,879 hires against a smaller gap | 22% of hires leave in their first year; the plan hires for that | Onboarding quality is a hiring-volume lever, not a nice-to-have |
| 61 more hires simulated than at average supply | A plan built on averages under-hires | Budget on the simulated figure; keep a reserve by department, not one central pool |
| Time to hire moves the cost most | Contractor cover is priced by the month a post stays open | Recruiting speed in tight markets (Munich customer service: 4.7 months) is worth more than a cheaper agency |
| A point of attrition nets most in Tech, costs money in Customer Service | People kept where demand shrinks become staff over demand | Aim retention spend where the plan hires; in shrinking cells, plan redeployment instead |
| No internal moves at a 10% skills overlap, 16 at 5% | No two roles in different departments share 10% of their ESCO skills, and few cells are left over demand once the plan stops backfilling | Mobility is a training decision with a price: the reskilling table lists the skills each move needs |

## Questions leaders will ask

| Question | The answer the analysis supports |
|---|---|
| "How many people do we need to hire?" | About 1,879 in three years, 681 in FY2027 (80% range 644-719), to meet the plan. More than the gap, because hires leave too. |
| "Which assumption should we worry about?" | Time to hire for the cost; for the number of hires, demand growth and the exit rate, which each move three-year hires by over 300 either way. The order is in section 6. |
| "Should we spend more on retention?" | Where the plan hires, yes: a point of attrition in Tech is worth a net €0.4M over three years in recruiting and contractor cost alone. Company-wide, most of the saving returns as staff over demand in Customer Service. |
| "Is retirement a risk?" | Not in this plan: 5 people reach their statutory pension age within three years. The labour market is the risk. |
| "Can we fill the gaps from inside?" | Barely: no moves at a 10% skills overlap, about 16 at 5%, each with the essential skills to train listed. Worth it where the roles are close; it is not how this plan closes its gap. |
| "Where else can we recruit from?" | Report section 4 names, for the hardest cells to fill, the outside occupations whose skills are closest, in the country's language: live chat operators and customer service representatives for Munich's customer service. |
| "Can we grow our own managers?" | About half of the next three years' management vacancies, on a strict reading of ready; nearly all if a rating of 3 counts. Agree the definition first. Directors are the thin layer: report section 7 lists the units where one is likely to be bought, and how many L5s to develop in each. |
| "How sure are you?" | The supply rule won a backtest against six others; its range held for 92% of cells and missed the company total, because attrition rose within the year. That miss is in the report, not tuned away. |

## Pitfalls

1. **A plan without a backtest.** Any rule looks plausible; only scoring it on a period it did not see shows whether
   it forecasts.
2. **Department turnover targets from one year.** The backtest says one year cannot separate a department's rate
   from its noise.
3. **Hiring to the gap.** Hires leave too; the plan solves for survivors, and so should the budget.
4. **Averages in, averages out.** The plan at average supply under-hires; budget on the simulated figure.
5. **Retention as one company number.** Keeping people where demand shrinks costs money; aim it where the plan
   hires.
6. **Drivers without owners.** A growth rate nobody signed is a guess in a spreadsheet; the worksheet makes someone
   own each one.
7. **A plan reviewed once a year.** Score every forecast against what happened each quarter, and change the rule
   when it loses.
8. **Succession by headcount.** Counting people one level below says nothing; count the ready ones, in the same site and department, against the vacancies the plan expects.
9. **Personal data beyond need.** The model needs cells, dates and pension-relevant fields, not names or reasons
   in free text.

## Adapting it to your organisation

- **Start here, without code.** The [workforce plan tool](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/) reads your staff list in the browser and
  gives turnover, needs, moves between sites, hires and costs. Its last section passes the first year to the People
  budget.
- **The full model on your own staff file.** Replace the source in `src/supply.py` (the checksum stops a silent change), keeping the
  fields the [extract specification](../templates/en/hris-extract-specification.md) lists.
- **Your drivers.** `VOLUME`, `PRODUCTIVITY`, `AUTOMATION` and `CONTRACTOR_PREMIUM` in `src/config.py`; the ranges
  for the sensitivity table in `src/sensitivity.py`.
- **The report's model without code.** The [Excel model](../deliverables/strategic_workforce_plan.xlsx) has the whole plan in live
  formulas with yellow levers; [its scenarios](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/velatura/)
  run in the browser.
