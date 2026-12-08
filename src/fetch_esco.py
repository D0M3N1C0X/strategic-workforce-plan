"""
ESCO v1.2.0, read from the crawl job-search-agent keeps on its `esco` branch (all of ESCO's occupations and skills,
with their names in 28 languages), at a pinned commit and checksum. Writes:

- data/sources/esco_skill_names.json.gz: every skill's URI, type and preferred name in English and Italian, in the
  order of job-search-agent's packed data (skills sorted by URI), so a skill's position there names it here;
- data/sources/esco_occupations.csv and esco_skills.csv: the twelve occupations in src/config.py and their skills,
  to read without code.

Fetching is split from parsing: the tests parse the captured twelve occupations offline.

    python src/fetch_esco.py               # needs network; run when job-search-agent packs a new ESCO version
"""
import csv
import gzip
import hashlib
import json
import urllib.request

import config as C

FIXTURE = C.ROOT / "tests" / "fixtures" / "esco_occupations.json"
NAME_LANGUAGES = ("en", "it")


def fetch() -> bytes:
    with urllib.request.urlopen(C.ESCO_DUMP_URL, timeout=120) as r:      # noqa: S310 - a fixed https URL
        raw = r.read()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != C.ESCO_DUMP_SHA256:
        raise SystemExit(f"the ESCO crawl at {C.ESCO_DUMP_COMMIT[:7]} has checksum {digest}, not the pinned one")
    return raw


def first(labels: dict, lang: str) -> str:
    return (labels.get(lang) or [""])[0]


def parse(dump: dict) -> tuple[list[dict], list[dict]]:
    """The mapped occupations and their skills, as the two CSVs hold them."""
    occs, skills = [], []
    for (dept, band), uuid in C.ESCO_OCCUPATIONS.items():
        uri = f"http://data.europa.eu/esco/occupation/{uuid}"
        o = dump["occupations"][uri]
        occs.append({"department": dept, "band": band, "uri": uri, "title": first(o["labels"], "en"),
                     "isco": o["code"], "version": dump["version"], "read": dump["built"]})
        skills += [{"occupation": uri, "skill": s, "label": first(dump["skills"][s]["labels"], "en"),
                    "relation": rel}
                   for rel in ("essential", "optional") for s in sorted(o[rel])]
    return occs, skills


def names(dump: dict) -> dict:
    uris = sorted(dump["skills"])
    return {"version": dump["version"], "built": dump["built"], "commit": C.ESCO_DUMP_COMMIT,
            "languages": list(NAME_LANGUAGES),
            "skills": [[u.rsplit("/", 1)[-1], dump["skills"][u].get("type", "")]
                       + [first(dump["skills"][u]["labels"], lang) for lang in NAME_LANGUAGES] for u in uris]}


def slim(dump: dict) -> dict:
    """The twelve occupations and their skills, nothing else: the fixture stays small."""
    occs = {f"http://data.europa.eu/esco/occupation/{u}" for u in C.ESCO_OCCUPATIONS.values()}
    keep = {s for o in occs for rel in ("essential", "optional") for s in dump["occupations"][o][rel]}
    return {"version": dump["version"], "built": dump["built"],
            "occupations": {o: {"code": dump["occupations"][o]["code"],
                                "essential": sorted(dump["occupations"][o]["essential"]),
                                "optional": sorted(dump["occupations"][o]["optional"]),
                                "labels": {"en": dump["occupations"][o]["labels"]["en"][:1]}}
                            for o in sorted(occs)},
            "skills": {s: {"type": dump["skills"][s].get("type", ""),
                           "labels": {lang: dump["skills"][s]["labels"].get(lang, [])[:1] for lang in NAME_LANGUAGES}}
                       for s in sorted(keep)}}


def write(dump: dict) -> None:
    occs, skills = parse(dump)
    with open(C.ESCO_OCC_FILE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(occs[0]))
        w.writeheader()
        w.writerows(occs)
    with open(C.ESCO_SKILLS_FILE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["occupation", "skill", "label", "relation"])
        w.writeheader()
        w.writerows(skills)
    body = json.dumps(names(dump), ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    C.ESCO_SKILL_NAMES.write_bytes(gzip.compress(body, mtime=0))


if __name__ == "__main__":
    dump = json.loads(gzip.decompress(fetch()))
    if dump["version"] != C.ESCO_VERSION:
        raise SystemExit(f"the crawl is ESCO {dump['version']}, the plan expects {C.ESCO_VERSION}")
    FIXTURE.write_text(json.dumps(slim(dump), sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    write(dump)
    print(f"{len(dump['skills'])} skill names -> {C.ESCO_SKILL_NAMES.relative_to(C.ROOT)}; "
          f"{len(C.ESCO_OCCUPATIONS)} occupations -> {C.ESCO_OCC_FILE.name}, {C.ESCO_SKILLS_FILE.name}")
