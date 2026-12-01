# Data

All synthetic. No real person is in this repository.

| File | Made by | What it is |
|---|---|---|
| `source/employees.csv` | copied from [hr-people-analytics](https://github.com/D0M3N1C0X/hr-people-analytics) at commit `201495b` | The 4,000-employee organisation analysed across the portfolio, seed 42: the same file, with the same checksum, as in [workforce-cost-model](https://github.com/D0M3N1C0X/workforce-cost-model) and [pay-transparency-readiness-kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit). SHA-256 `3727232…7da79c`, pinned in `src/config.py` and checked on every build. |

The plan reads these columns:

| Column | Used as |
|---|---|
| `employee_id` | the person |
| `country`, `department`, `job_level` | the planning cell |
| `hire_date`, `exit_date` | who is employed on a day; `exit_date` is known only for FY2026 (July 2025 to June 2026) |
| `tenure_months`, `months_since_promotion` | the date of the last promotion: to the snapshot for those employed, to the exit date for leavers; none if the person was never promoted (months since promotion equal to tenure) |

## Official sources (`sources/`)

| File | From | Read |
|---|---|---|
| `retirement_ages.csv` | INPS circular 28/2026 (Italy); Ustawa o emeryturach i rentach z FUS, art. 24, Dz.U. 2026 poz. 1533 (Poland); SGB VI § 235 (Germany); LGSS, seventh transitional provision (Spain) | 30 November 2026; each row names its source |
| `eurostat_jvr.csv` | Eurostat `jvs_q_r21`, job vacancy rate by NACE Rev. 2.1, not seasonally adjusted; `p` = provisional | written by `src/fetch_eurostat.py`, dataset updated 19 November 2026 |
| `esco_occupations.csv`, `esco_skills.csv` | ESCO REST API (`ec.europa.eu/esco/api`): the twelve occupations in `src/config.py` and their essential and optional skills, written by `src/fetch_esco.py` | 30 November 2026 |
