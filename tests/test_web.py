"""The pages in web/: their files come from the model, both languages say everything, the offline copy is complete, the
borrowed files are the ones pinned, and the page keeps its promise that nothing leaves the computer."""
import re

import build_tool
import config as C
import demand
import engine

WEB = C.ROOT / "web"
VIEWS = [WEB / "app.js", *sorted((WEB / "ws").glob("*.js"))]


def test_the_tools_files_are_current():
    files = [*(WEB / n for n in ("tool.json", "sample_staff.csv", "template_staff.csv")), build_tool.VECTORS]
    before = {p: p.read_bytes() for p in files}
    inp = engine.inputs(demand.plan())
    build_tool.main(engine.run(inp), inp)
    assert [p.name for p, b in before.items() if p.read_bytes() != b] == []


def test_files_shared_with_the_people_budget_are_the_pinned_ones():
    build_tool.verify()
    assert {p.name for p in (WEB / "budget").iterdir()} == {p.name for p in C.BUDGET_FILES if p.parent.name == "budget"}


def _words():
    en, it = (WEB / "text.js").read_text(encoding="utf-8").split("\n  it: {")
    return [dict(re.findall(r'\b(\w+): "((?:[^"\\]|\\.)*)"', part)) for part in (en, it)]


def test_every_text_in_both_languages():
    en, it = _words()
    assert set(en) == set(it)
    holes = lambda s: set(re.findall(r"\{\w+\}", s))
    assert [k for k in en if holes(en[k]) != holes(it[k])] == []
    page = (WEB / "index.html").read_text(encoding="utf-8")
    code = "\n".join(p.read_text(encoding="utf-8") for p in VIEWS)
    used = set(re.findall(r'data-i18n="(\w+)"', page)) | set(re.findall(r'\bt\("(\w+)"', code))
    used |= {k for a in re.findall(r'data-i18n-attr="([^"]+)"', page) for k in re.findall(r":(\w+)", a)}
    many = set(re.findall(r'A\.many\("(\w+)"', code))
    assert (used | many | {f"{k}1" for k in many}) - set(en) == set()


def test_no_text_is_left_over():
    en, _ = _words()
    code = "\n".join(p.read_text(encoding="utf-8") for p in [*VIEWS, WEB / "staff.js", WEB / "index.html"])
    built = re.compile(r"^(k|f|why|without|y|law|mk|mc|dk|sp|sp1|g)_")
    named = lambda k: re.search(rf'["\'`:]{k}["\'`;]', code) or (k.endswith("1") and re.search(rf'"{k[:-1]}"', code))
    assert [k for k in en if not built.match(k) and k != "look" and not named(k)] == []
    issues = set(re.findall(r'add\("(\w+)"', (WEB / "staff.js").read_text(encoding="utf-8")))
    assert issues == {k[2:] for k in en if k.startswith("k_")}


def test_the_sample_company_is_as_big_as_the_page_says():
    snap = C.SNAPSHOT.isoformat()
    rows = [r.split(",") for r in (WEB / "sample_staff.csv").read_text(encoding="utf-8").splitlines()]
    at = rows[0].index("exit_date")
    people = sum(1 for r in rows[1:] if not r[at] or r[at] > snap)
    en, it = _words()
    assert f"{people:,} people" in en["sampleOn"]
    assert f"{people:,}".replace(",", ".") + " persone" in it["sampleOn"]


def test_the_offline_copy_holds_every_file_of_the_tool():
    listed = set(re.findall(r'"([\w./-]+\.\w+)"', (WEB / "sw.js").read_text(encoding="utf-8")))
    kinds = (".js", ".css", ".json", ".csv", ".svg", ".woff2", ".webmanifest")
    files = {p.relative_to(WEB).as_posix() for p in WEB.rglob("*.*") if p.suffix in kinds}
    assert {f for f in files if not f.startswith("velatura/")} - {"sw.js"} <= listed
    assert [f for f in listed if not (WEB / f).exists()] == []


def test_the_page_loads_nothing_from_outside():
    page = (WEB / "index.html").read_text(encoding="utf-8")
    assert "connect-src 'self'" in page
    assert not re.search(r'<(script|link|img)[^>]+(src|href)="https?://', page)
    for js in WEB.rglob("*.js"):
        assert not re.search(r"fetch\(\s*[\"'`]https?:", js.read_text(encoding="utf-8")), js.name
