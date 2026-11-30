"""Official sources: pension ages as the texts set them, Eurostat parsed offline from a captured payload."""
import json

import pandas as pd
import pytest

import config as C
import fetch_eurostat
import sources


@pytest.mark.parametrize("country, sex, birth, year, age", [
    ("IT", "M", 1960, 2026, 67.0), ("IT", "F", 1960, 2027, 67 + 1 / 12), ("IT", "M", 1961, 2028, 67.25),
    ("IT", "M", 1963, 2030, 67.25),                      # held until the next adjustment
    ("PL", "F", 1966, 2026, 60.0), ("PL", "M", 1961, 2026, 65.0),
    ("DE", "F", 1960, 2026, 66 + 4 / 12), ("DE", "M", 1963, 2030, 66 + 10 / 12), ("DE", "M", 1970, 2037, 67.0),
    ("ES", "M", 1960, 2026, 66 + 10 / 12), ("ES", "F", 1962, 2029, 67.0),
])
def test_statutory_ages(country, sex, birth, year, age):
    assert sources.statutory_age(country, sex, birth, year) == pytest.approx(age)


def test_spanish_long_career():
    assert sources.statutory_age("ES", "M", 1962, 2027, long_career=True) == 65.0


def test_years_to_pension():
    assert sources.years_to_pension("PL", "F", 59) == pytest.approx(0.5)
    assert sources.years_to_pension("IT", "M", 30) > 36


def test_eurostat_parsed_offline():
    d = json.loads((C.ROOT / "tests" / "fixtures" / "eurostat_jvr.json").read_text(encoding="utf-8"))
    rows = fetch_eurostat.parse(d)
    saved = pd.read_csv(C.VACANCIES, comment="#", keep_default_na=False)
    assert len(rows) == len(saved)
    assert {r["geo"] for r in rows} == {"IT", "PL", "DE", "ES", "EU27_2020"}
    assert all(q in {r["quarter"] for r in rows} for q in C.VACANCY_QUARTERS)


def test_hire_months_within_bounds_and_ordered():
    h = sources.hire_months().set_index(["country", "department"])
    lo, hi = C.HIRE_MONTHS_BOUNDS
    assert h["months"].between(lo, hi).all()
    assert h.loc[("DE", "Customer Service"), "months"] == h["months"].max()
    assert h.loc[("IT", "Finance"), "nace"] == C.ALL_NACE      # no published rate: the country's total


def test_rules_file_cites_a_source_for_every_row():
    assert all(r["source"] and r["read"] for r in sources.rules())
