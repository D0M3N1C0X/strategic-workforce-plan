"""
ESCO for the plan: job-search-agent's occupation matcher and its packed ESCO v1.2.0 (every occupation, its essential
and optional skills, its names in English, Italian, Polish, German and Spanish), with the full skill names fetch_esco.py
wrote. Skills are numbered by their position in the packed data; the names file is checked to line up with it.
"""
import gzip
import json
from functools import cache

from jsa.esco import Esco, title_key

import config as C


@cache
def esco() -> Esco:
    e = Esco.load(C.ESCO_LANGUAGES)      # with job-search-agent's titles ESCO lacks ("Personalreferent", "HR manager")
    if e is None:
        raise SystemExit("job-search-agent's ESCO data is missing: pip install -r requirements.txt")
    if e.index.get("version") != C.ESCO_VERSION:
        raise SystemExit(f"job-search-agent packs ESCO {e.index.get('version')}, the plan expects {C.ESCO_VERSION}")
    return e


@cache
def _names() -> dict:
    n = json.loads(gzip.decompress(C.ESCO_SKILL_NAMES.read_bytes()))
    types = [row[1] for row in n["skills"]]
    if n["version"] != C.ESCO_VERSION or types != esco().skill_types:
        raise SystemExit(f"{C.ESCO_SKILL_NAMES.name} does not line up with job-search-agent's ESCO data: "
                         "run src/fetch_esco.py")
    return n


def occupation(key: str) -> int:
    """An occupation's position, from its UUID, URI or ESCO code."""
    found = esco().find(key)
    if found is None:
        raise KeyError(key)
    return found


def name(occ: int, lang: str = "en") -> str:
    return esco().name(occ, lang)


def code(occ: int) -> str:
    return esco().occupations[occ].code


def uri(occ: int) -> str:
    return esco().occupations[occ].uri


def skill_name(skill: int, lang: str = "en") -> str:
    n = _names()
    row = n["skills"][skill]
    return row[2 + n["languages"].index(lang)] if lang in n["languages"] and row[2 + n["languages"].index(lang)] \
        else row[2]


def skill_uri(skill: int) -> str:
    return "http://data.europa.eu/esco/skill/" + _names()["skills"][skill][0]


def essential(occ: int) -> tuple[int, ...]:
    return esco().occupations[occ].essential


def weights(occ: int) -> dict[int, float]:
    """An occupation's skills, an essential one counting 1 and an optional one OPTIONAL_WEIGHT."""
    o = esco().occupations[occ]
    w = {s: C.OPTIONAL_WEIGHT for s in o.optional}
    w.update({s: 1.0 for s in o.essential})
    return w


def classify(title: str) -> list:
    """The occupations a job title names in any of the loaded languages, best first (job-search-agent's matcher):
    the longest run of the title's words that is a name of one."""
    return esco().classify(title)


def guess(title: str, limit: int = 3) -> list:
    """For a title no name matches: occupations whose names share its rarer words. A hint, never an answer."""
    return esco().guess(title, limit)


def proximity(a: int, b: int) -> float:
    """1 for the same occupation, 0.9 for a narrower or broader one, then by the ISCO digits they share."""
    return esco().proximity(a, b)


def key(title: str) -> str:
    return title_key(title)


def version() -> dict:
    return {"version": esco().index.get("version"), "built": esco().index.get("built"),
            "occupations": len(esco().occupations), "skills": len(esco().skill_types)}
