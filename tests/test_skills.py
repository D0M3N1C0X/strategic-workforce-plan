"""Skills: ESCO parsed offline, the similarity index behaves, moves respect their rules."""
import json

import pandas as pd
import pytest

import config as C
import demand
import fetch_esco
import skills


@pytest.fixture(scope="module")
def sk():
    return skills.run(demand.plan(300))


def test_esco_parsed_offline_matches_the_files():
    payloads = json.loads(fetch_esco.FIXTURE.read_text(encoding="utf-8"))
    assert set(payloads) == set(C.ESCO_OCCUPATIONS.values())
    saved = pd.read_csv(C.ESCO_SKILLS_FILE)
    parsed = sum(len(fetch_esco.parse(p)[1]) for p in payloads.values())
    assert parsed == len(saved)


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
