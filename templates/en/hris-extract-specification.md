# HRIS extract specification for the workforce plan

**To:** HRIS / payroll data owner · **From:** people analytics · **Needed by:** [date, 10 weeks before budget]

The plan projects how many of today's staff are still here in three years, cell by cell (country, department,
level). It needs one row per person employed at any point in the history window, and nothing it does not use.

## Window and format

- **Snapshot date:** [last day of the closed month]. **History:** at least 12 months before it; 36 months if
  available (three years let the backtest test the rule on several half-years, not one).
- CSV, UTF-8, one row per person, ISO dates (YYYY-MM-DD). Send the file's SHA-256 with it; the model refuses a file
  whose checksum changes without notice.

## Fields

| Field | Example | Why the model needs it |
|---|---|---|
| `employee_id` | pseudonymised, e.g. E04217 | To follow a person through the window; not a payroll number or a name |
| `country` | IT | Cell; cost rules; pension age |
| `department` | Customer Service | Cell |
| `job_level` | L3 | Cell; promotion ladder |
| `hire_date` | 2023-04-03 | Tenure: new joiners leave more often |
| `exit_date` | 2026-02-28, empty if employed | Exits: the core of supply |
| `exit_type` | voluntary / involuntary / retirement / end of contract | To separate what the plan projects from what it decides |
| `promotion_dates` | 2024-07-01;2025-07-01 | Promotions; if unavailable, months since the last promotion |
| `birth_year` | 1971 | Statutory pension age |
| `sex` | F, as recorded for pension purposes | Needed only where the statutory pension age differs by sex (Poland); omit elsewhere |
| `site` | Milan | Moves between sites; without it each country counts as one site |
| `annual_base_pay_eur` | 41,500 | Cell average for cost; can be sent as cell averages instead |
| `contract_type`, `contract_end` | fixed-term, 2027-06-30 | Fixed-term ends are planned, not predicted |

## Not needed: do not send

Names, addresses, national identifiers, free-text exit reasons, performance ratings, health or absence data. The plan
works on cells; data minimisation is a GDPR principle (Art. 5(1)(c)), and a narrower extract is a faster approval.

## Using the browser tool

The [workforce plan tool](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/) reads the same file; only `department` is
required, and people who left stay in the file with their `exit_date`. Two years of leavers let it test its rates on
twelve months instead of six.

## Checks on receipt

- [ ] Headcount on the snapshot date matches the HRIS report for the same date (±0)
- [ ] Every `exit_date` is after `hire_date`; no exit after the snapshot
- [ ] Every cell's level exists in the department's ladder
- [ ] Exits in the window match the turnover report for the same months
- [ ] Checksum recorded in the plan's run log

**Approved by:** HRIS owner ______ · Data protection ______ · Date ______
