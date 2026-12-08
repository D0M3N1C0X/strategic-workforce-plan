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
| `esco_occupations.csv`, `esco_skills.csv` | ESCO v1.2.0: the twelve occupations in `src/config.py` and their essential and optional skills, written by `src/fetch_esco.py` from the crawl [job-search-agent](https://github.com/D0M3N1C0X/job-search-agent) keeps on its `esco` branch (commit and SHA-256 pinned in `src/config.py`) | ESCO API read 8 December 2026 |
| `esco_skill_names.json.gz` | the same crawl: every ESCO skill's URI, type and preferred name in English and Italian, in the order of job-search-agent's packed data | 8 December 2026 |

ESCO is published by the European Commission and reused here under CC BY 4.0 (Commission Decision 2011/833/EU);
this copy keeps only the fields above. The European Commission does not endorse this project.

## The organisation's job titles (`source/job_titles.csv`)

Synthetic: one local title per country, department and band, as an HRIS in Milan, Kraków, Munich and Barcelona would
hold it. `src/titles.py` reads them as ESCO occupations; nothing else in the plan depends on them.
