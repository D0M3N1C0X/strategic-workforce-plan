"""
The ESCO occupations the plan uses, with their essential and optional skills, from the ESCO REST API, written to
data/sources/esco_occupations.csv and data/sources/esco_skills.csv. Fetching is split from parsing: the tests parse
the captured occupations offline.

    python src/fetch_esco.py               # needs network; run when ESCO publishes a new version
"""
import csv
import json
import urllib.request
from datetime import date

import config as C

FIXTURE = C.ROOT / "tests" / "fixtures" / "esco_occupations.json"


def fetch(uuid: str) -> dict:
    url = f"{C.ESCO_API}/resource/occupation?uri=http://data.europa.eu/esco/occupation/{uuid}&language=en"
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


def parse(d: dict) -> tuple[dict, list[dict]]:
    occ = {"uri": d["uri"], "title": d["title"], "isco": d.get("code", "")}
    skills = [{"occupation": d["uri"], "skill": s["uri"], "label": s["title"], "relation": rel}
              for key, rel in (("hasEssentialSkill", "essential"), ("hasOptionalSkill", "optional"))
              for s in d["_links"].get(key, [])]
    return occ, skills


def write(payloads: dict, read: str) -> None:
    occs, skills = [], []
    for (dept, band), uuid in C.ESCO_OCCUPATIONS.items():
        o, s = parse(payloads[uuid])
        occs.append({"department": dept, "band": band, **o, "read": read})
        skills += s
    with open(C.ESCO_OCC_FILE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["department", "band", "uri", "title", "isco", "read"])
        w.writeheader()
        w.writerows(occs)
    with open(C.ESCO_SKILLS_FILE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["occupation", "skill", "label", "relation"])
        w.writeheader()
        w.writerows(sorted(skills, key=lambda r: (r["occupation"], r["relation"], r["skill"])))


def slim(d: dict) -> dict:
    """What parse() reads, nothing else: the fixture stays small."""
    keep = ("hasEssentialSkill", "hasOptionalSkill")
    return {"uri": d["uri"], "title": d["title"], "code": d.get("code", ""),
            "_links": {k: [{"uri": s["uri"], "title": s["title"]} for s in d["_links"].get(k, [])] for k in keep}}


if __name__ == "__main__":
    payloads = {u: slim(fetch(u)) for u in C.ESCO_OCCUPATIONS.values()}
    FIXTURE.write_text(json.dumps(payloads, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    write(payloads, date.today().isoformat())
    print(f"{len(payloads)} occupations -> {C.ESCO_OCC_FILE.relative_to(C.ROOT)}, {C.ESCO_SKILLS_FILE.name}")
