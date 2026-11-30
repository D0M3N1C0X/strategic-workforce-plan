"""
The plan's two official inputs, read at source and kept as data with where and when they were read.

1. **Statutory pension ages** (data/sources/retirement_ages.csv): Italy from INPS's circular 28/2026 on the 2026 budget
   law (67 in 2026, 67 and 1 month in 2027, 67 and 3 months from 2028), Poland from art. 24 of the pension act
   (60 for women, 65 for men, consolidated text of November 2026), Germany from § 235 SGB VI by year of birth,
   Spain from the LGSS's seventh transitional provision (66 and 10 months in 2026, 67 from 2027, 65 with a long
   career). The supply projection retires each person in the year they reach their age.
2. **Job vacancy rates** (data/sources/eurostat_jvr.csv, Eurostat jvs_q_r21): how many posts stand empty for each
   one filled, by country and sector, over the last four quarters published. A department hires from the sector
   closest to its work (config.DEPT_NACE); its time to hire is workforce-cost-model's two months at the EU's average
   rate, scaled by how much tighter or looser its own market is.
"""
import csv

import numpy as np
import pandas as pd

import config as C
import wcm


def rules() -> list[dict]:
    with open(C.RETIREMENT, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def statutory_age(country: str, sex: str, birth_year: int, year: int, long_career: bool = False) -> float:
    """The age, in years, at which a person reaches the statutory pension age in a given calendar year."""
    if long_career and country == "ES":
        return C.ES_LONG_CAREER_AGE
    best = None
    for r in rules():
        if r["country"] != country or r["sex"] not in ("all", sex):
            continue
        if r["rule"] == "birth" and int(r["birth_from"]) <= birth_year <= int(r["birth_to"]):
            return int(r["age_years"]) + int(r["age_months"]) / 12
        if r["rule"] == "year" and int(r["from_year"]) <= year and (best is None or int(r["from_year"]) >= best[0]):
            best = (int(r["from_year"]), int(r["age_years"]) + int(r["age_months"]) / 12)
    if best is None:
        raise ValueError(f"no pension age for {country} {sex} born {birth_year} in {year}")
    return best[1]


def years_to_pension(country: str, sex: str, age: int, long_career: bool = False) -> float:
    """Years from the snapshot to the statutory pension age. The file holds age in whole years: the person is taken
    to be half-way through it, born in the middle of the year."""
    exact = age + 0.5
    birth = C.SNAPSHOT.year - age
    a = statutory_age(country, sex, birth, C.SNAPSHOT.year, long_career)
    for _ in range(3):                           # the age can depend on the year it is reached
        year = int(C.SNAPSHOT.year + 0.5 + (a - exact))
        a = statutory_age(country, sex, birth, year, long_career)
    return max(0.0, a - exact)


def pension_years(people: pd.DataFrame, long_career: bool = False) -> np.ndarray:
    return np.array([years_to_pension(c, g, int(a), long_career)
                     for c, g, a in zip(people["country"], people["gender"], people["age"], strict=True)])


def vacancies() -> pd.DataFrame:
    v = pd.read_csv(C.VACANCIES, comment="#", keep_default_na=False)
    v["jvr"] = v["jvr"].astype(float)
    return v[v["quarter"].isin(C.VACANCY_QUARTERS)]


def vacancy_rate() -> pd.Series:
    """Average job vacancy rate over the four quarters, by (geo, NACE section)."""
    return vacancies().groupby(["geo", "nace"])["jvr"].mean()


def hire_months() -> pd.DataFrame:
    """Months to fill a vacancy by country and department: workforce-cost-model's time to hire, times the
    department's sector vacancy rate in the country over the EU's rate for all activities, within bounds. Where
    Eurostat has no figure for a sector (Italy's finance), the country's all-activity rate stands in."""
    jvr = vacancy_rate()
    eu = jvr[("EU27_2020", C.ALL_NACE)]
    base = float(wcm.CONFIG.TIME_TO_HIRE)
    rows = []
    for c in C.COUNTRIES:
        for d in C.DEPARTMENTS:
            nace = C.DEPT_NACE[d]
            rate, used = (jvr[(c, nace)], nace) if (c, nace) in jvr.index else (jvr[(c, C.ALL_NACE)], C.ALL_NACE)
            months = float(np.clip(base * rate / eu, *C.HIRE_MONTHS_BOUNDS))
            rows.append({"country": c, "department": d, "nace": used, "vacancy_rate": round(float(rate), 4),
                         "months": round(months, 4)})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    print(hire_months().pivot(index="department", columns="country", values="months").round(2))
    print(statutory_age("IT", "M", 1962, 2029), statutory_age("DE", "F", 1963, 2029),
          statutory_age("ES", "M", 1961, 2026))
