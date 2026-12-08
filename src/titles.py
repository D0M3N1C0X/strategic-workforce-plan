"""
Job titles to ESCO occupations, in any of the four countries' languages or English.

An organisation's own titles ("Kundenberater (m/w/d)", "Specjalista ds. kadr") are read by job-search-agent's matcher:
the longest run of a title's words that is a name of an ESCO occupation, or a title job-search-agent lists for one. A
title no name covers gets guesses from its rarer words, marked as such. The proposal is a starting point: someone who
knows the work confirms it, and the plan uses the confirmed mapping (ESCO_OCCUPATIONS in config.py).

    python src/titles.py                      # the organisation's titles (data/source/job_titles.csv)
    python src/titles.py my_titles.csv        # any CSV with a `title` column; writes my_titles_esco.csv beside it
"""
import sys
from pathlib import Path

import pandas as pd

import config as C
import esco_data as E

# How the proposal relates to the confirmed occupation, from job-search-agent's proximity.
AGREEMENT = ((1.0, "same"), (0.75, "same ISCO group"), (0.5, "nearby"), (0.0, "different"))


def propose(title: str) -> dict:
    """The best reading of one title, with what earned it."""
    found = E.classify(title)
    if found:
        best = found[0]
        return {"occupation": best.occupation, "status": "named", "matched": best.label,
                "confidence": best.confidence, "source": "job-search-agent titles" if best.market else "ESCO",
                "alternatives": [m.occupation for m in found[1:4]]}
    hints = E.guess(title)
    if hints:
        return {"occupation": hints[0].occupation, "status": "guess", "matched": hints[0].label,
                "confidence": hints[0].confidence, "source": "ESCO", "alternatives": [m.occupation for m in hints[1:]]}
    return {"occupation": None, "status": "none", "matched": "", "confidence": 0.0, "source": "", "alternatives": []}


def describe(p: dict, lang: str = "en") -> dict:
    occ = p["occupation"]
    return {"esco_code": E.code(occ) if occ is not None else "", "esco_occupation": E.name(occ, lang) if occ is not None
            else "", "esco_uri": E.uri(occ) if occ is not None else "", "status": p["status"],
            "matched_words": p["matched"], "confidence": p["confidence"], "source": p["source"],
            "alternatives": "; ".join(E.name(o, lang) for o in p["alternatives"])}


def agreement(proposed: int | None, confirmed: int) -> str:
    if proposed is None:
        return "none"
    prox = E.proximity(proposed, confirmed)
    return next(label for floor, label in AGREEMENT if prox >= floor)


def organisation() -> pd.DataFrame:
    """The organisation's titles, each with the proposal and how it compares with the confirmed occupation."""
    t = pd.read_csv(C.JOB_TITLES_FILE)
    rows = []
    for r in t.itertuples(index=False):
        p = propose(r.title)
        confirmed = E.occupation(C.ESCO_OCCUPATIONS[(r.department, r.band)])
        rows.append({"country": r.country, "department": r.department, "band": r.band, "title": r.title,
                     **describe(p), "confirmed": E.name(confirmed), "agreement": agreement(p["occupation"], confirmed)})
    return pd.DataFrame(rows)


def summary(m: pd.DataFrame) -> dict:
    return {"titles": len(m), "named": int((m["status"] == "named").sum()),
            "guess": int((m["status"] == "guess").sum()), "none": int((m["status"] == "none").sum()),
            **{label: int((m["agreement"] == label).sum()) for _, label in AGREEMENT}}


def main(argv: list[str]) -> None:
    if not argv:
        m = organisation()
        print(m[["country", "title", "esco_occupation", "status", "confidence", "confirmed", "agreement"]]
              .to_string(index=False))
        print(summary(m))
        return
    src = Path(argv[0])
    t = pd.read_csv(src)
    if "title" not in t.columns:
        raise SystemExit(f"{src} has no `title` column")
    out = pd.concat([t, pd.DataFrame([describe(propose(str(x))) for x in t["title"]])], axis=1)
    dest = src.with_name(src.stem + "_esco.csv")
    out.to_csv(dest, index=False)
    print(f"{len(out)} titles -> {dest}: {int((out['status'] == 'named').sum())} named, "
          f"{int((out['status'] == 'guess').sum())} guessed, {int((out['status'] == 'none').sum())} with no reading")


if __name__ == "__main__":
    main(sys.argv[1:])
