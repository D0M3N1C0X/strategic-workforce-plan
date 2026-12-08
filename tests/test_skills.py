"""Skills: ESCO parsed offline and lined up with job-search-agent's data, titles read in five languages, the
similarity index behaves, moves, reskilling and talent pools respect their rules."""
import json

import pandas as pd
import pytest

import config as C
import demand
import esco_data as E
import fetch_esco
import skills
import titles


@pytest.fixture(scope="module")
def sk():
    return skills.run(demand.plan(300))


def fixture():
    return json.loads(fetch_esco.FIXTURE.read_text(encoding="utf-8"))


def test_esco_parsed_offline_matches_the_files():
    occs, rows = fetch_esco.parse(fixture())
    saved = pd.read_csv(C.ESCO_SKILLS_FILE)
    assert len(rows) == len(saved)
    assert list(saved["skill"]) == [r["skill"] for r in rows]
    assert {o["version"] for o in occs} == {C.ESCO_VERSION}


def test_skill_positions_line_up_with_job_search_agent():
    """A skill's position in job-search-agent's pack names the same URI in the names file, for every mapped role."""
    dump = fixture()
    for uuid in C.ESCO_OCCUPATIONS.values():
        occ = E.occupation(uuid)
        o = dump["occupations"][E.uri(occ)]
        for rel in ("essential", "optional"):
            ours = sorted(E.skill_uri(s) for s in getattr(E.esco().occupations[occ], rel))
            assert ours == sorted(o[rel]), (uuid, rel)
        for s in E.essential(occ):
            assert E.skill_name(s) == dump["skills"][E.skill_uri(s)]["labels"]["en"][0]


def test_titles_read_in_the_countries_languages():
    for title, expected in [("Personalreferent", "human resources officer"), ("Teleoperador", "call centre agent"),
                            ("Specjalista ds. kadr", "human resources officer"),
                            ("Impiegato back office", "back office specialist")]:
        p = titles.propose(title)
        assert p["status"] == "named" and E.name(p["occupation"]) == expected, title


def test_titles_never_invent_a_reading():
    p = titles.propose("zzqx")
    assert p["status"] == "none" and p["occupation"] is None


def test_organisation_titles_compared_with_the_confirmed_mapping():
    m = titles.organisation()
    assert len(m) == len(C.COUNTRIES) * len(C.ESCO_OCCUPATIONS)
    assert set(m["agreement"]) <= {"same", "same ISCO group", "nearby", "different", "none"}
    same = m[m["agreement"] == "same"]
    assert (same["esco_occupation"] == same["confirmed"]).all()


def test_titles_cli_writes_beside_the_input(tmp_path):
    src = tmp_path / "t.csv"
    pd.DataFrame({"id": [1, 2], "title": ["Softwarearchitekt", "zzqx"]}).to_csv(src, index=False)
    titles.main([str(src)])
    out = pd.read_csv(tmp_path / "t_esco.csv")
    assert list(out["id"]) == [1, 2]
    assert list(out["status"]) == ["named", "none"]


def test_retraining_counts_missing_essential_skills():
    a, b = ("Customer Service", "junior"), ("Sales", "junior")
    gap = skills.missing(a, b)
    assert set(gap) <= set(E.essential(skills.position(b)))
    assert not set(gap) & set(E.weights(skills.position(a)))
    assert skills.retrain_months(a, b) == pytest.approx(C.MAX_RETRAIN_MONTHS * len(gap)
                                                        / len(E.essential(skills.position(b))))
    assert skills.retrain_months(a, a) == 0.0


def test_similarity_properties():
    a, b = {"x": 1.0, "y": 0.5}, {"x": 1.0, "z": 1.0}
    assert skills.similarity(a, a) == 1.0
    assert skills.similarity(a, b) == skills.similarity(b, a) == pytest.approx(1 / 2.5)
    assert skills.similarity(a, {}) == 0.0


def test_matrix_is_symmetric_with_unit_diagonal(sk):
    m = sk["matrix"]
    assert (m.to_numpy().diagonal() == 1).all()
    assert (abs(m - m.T) < 1e-12).all().all()


def test_moves_follow_the_rules(sk):
    mv = sk["moves"]
    assert (mv["similarity"] >= C.MOVE_THRESHOLD).all()
    assert (mv["from"] != mv["to"]).all()
    assert (mv["net"] == mv["saved"] - mv["retraining_cost"]).all()


def test_lower_threshold_never_moves_fewer(sk):
    s = sk["sensitivity"].sort_values("threshold")
    assert all(a >= b - 1e-9 for a, b in zip(s["people"], s["people"].iloc[1:], strict=False))


def test_band():
    assert [skills.band(lv) for lv in C.LEVELS] == ["junior"] * 3 + ["senior"] * 3


def test_reskilling_lists_the_skills_counted(sk):
    for r in sk["reskilling"].to_dict("records"):
        assert r["to_train"] == len(r["skills"].split("; ")) if r["skills"] else r["to_train"] == 0
        assert 0 <= r["retrain_months"] <= C.MAX_RETRAIN_MONTHS


def test_talent_pools_look_outside_and_rank(sk):
    p = sk["pools"]
    assert len(p) == C.POOL_CELLS * C.POOL_SIZE
    mapped = {E.code(skills.position(k)) for k in C.ESCO_OCCUPATIONS}
    assert not set(p["code"]) & mapped
    for _, g in p.groupby(["country", "department", "band"]):
        assert list(g["similarity"]) == sorted(g["similarity"], reverse=True)
    de = p[p["country"] == "DE"]
    assert (de["occupation"] != de["english"]).any()      # named in German
