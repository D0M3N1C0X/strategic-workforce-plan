"""
Eurostat's job vacancy rate by NACE Rev. 2.1 section (jvs_q_r21, the dataset that replaced jvs_q_nace2 from 2026),
for the four countries and the EU, written to data/sources/eurostat_jvr.csv.
Fetching is split from parsing: the test suite parses a captured payload, offline, and the pipeline reads the CSV.

    python src/fetch_eurostat.py            # needs network; run when Eurostat publishes a new quarter
"""
import csv
import itertools
import json
import urllib.request

import config as C

URL = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/jvs_q_r21?"
       "geo=IT&geo=PL&geo=DE&geo=ES&geo=EU27_2020&sizeclas=TOTAL&s_adj=NSA&indic_em=JVR&sinceTimePeriod=2025-Q3"
       "&nace_r2_1=B-T&nace_r2_1=G&nace_r2_1=H&nace_r2_1=K&nace_r2_1=L&nace_r2_1=N&nace_r2_1=O&lang=EN")


def fetch() -> dict:
    with urllib.request.urlopen(URL, timeout=60) as r:
        return json.load(r)


def parse(d: dict) -> list[dict]:
    """JSON-stat to rows: one per country, NACE section and quarter, with Eurostat's flag (p = provisional)."""
    dims = d["id"]
    cats = [[c for c, _ in sorted(d["dimension"][k]["category"]["index"].items(), key=lambda x: x[1])] for k in dims]
    rows = []
    for idx, combo in enumerate(itertools.product(*cats)):
        v = d["value"].get(str(idx))
        if v is None:
            continue
        key = dict(zip(dims, combo, strict=True))
        rows.append({"geo": key["geo"], "nace": key["nace_r2_1"], "quarter": key["time"], "jvr": float(v),
                     "flag": d.get("status", {}).get(str(idx), "")})
    return sorted(rows, key=lambda r: (r["geo"], r["nace"], r["quarter"]))


def write(rows: list[dict], updated: str) -> None:
    C.VACANCIES.parent.mkdir(parents=True, exist_ok=True)
    with open(C.VACANCIES, "w", newline="", encoding="utf-8") as f:
        f.write(f"# Eurostat jvs_q_r21, job vacancy rate (%), NACE Rev. 2.1, NSA, updated {updated}\n")
        w = csv.DictWriter(f, fieldnames=["geo", "nace", "quarter", "jvr", "flag"])
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    data = fetch()
    write(parse(data), data["updated"])
    print(f"{C.VACANCIES.relative_to(C.ROOT)}: {len(parse(data))} rows")
