"""The one-page brief: rendered from the current HTML, one page, rebuilt byte for byte, and quoting the pipeline."""
import hashlib
import re

import pandas as pd

import build_brief
import config as C

DELIV = C.ROOT / "deliverables"


def test_pdf_was_rendered_from_the_current_brief():
    recorded = (DELIV / "brief.pdf.sha256").read_text().split()[0]
    assert recorded == hashlib.sha256((DELIV / "brief.html").read_bytes()).hexdigest(), (
        "deliverables/brief.html changed: run python tools/render_brief.py")


def test_pdf_is_one_page():
    pdf = (DELIV / "brief.pdf").read_bytes()
    assert len(re.findall(rb"/Type\s*/Page(?!s)", pdf)) == 1


def test_brief_is_rebuilt_byte_for_byte():
    before = (DELIV / "brief.html").read_text(encoding="utf-8")
    assert build_brief.build() == before


def test_brief_carries_the_report_figures():
    page = (DELIV / "brief.html").read_text(encoding="utf-8")
    md = (C.REPORTS / "plan.md").read_text(encoding="utf-8")
    y = pd.read_csv(C.REPORTS / "plan_by_year.csv")
    hires = f"{round(y['hires'].sum()):,}"
    cost = f"€{(y['hiring_cost'] + y['contractor_cost']).sum() / 1e6:.1f}M"
    for figure in (hires, cost):
        assert figure in page and figure in md
    dep = pd.read_csv(C.REPORTS / "plan_by_department.csv")
    for v in dep["hires"]:
        assert f"<b>{round(v):,}</b>" in page
    s = pd.read_csv(C.REPORTS / "supply.csv")
    assert f"{round(s[s['country'] == 'All']['supply'].iloc[-1]):,}" in page
