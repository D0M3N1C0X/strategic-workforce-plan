"""
The one-page brief for the budget meeting: deliverables/brief.html, every figure read from the CSVs the pipeline
writes next to the report, so the two cannot disagree.

Four decisions, the caveat each needs, and what the plan cannot say. Built for A4; tools/render_brief.py renders the
PDF and refuses to write it if it runs past one page.
"""
import html

import pandas as pd

import config as C

OUT = C.ROOT / "deliverables" / "brief.html"
SITE = "https://d0m3n1c0x.github.io/strategic-workforce-plan/"
COUNTRY = {"IT": "Milan", "PL": "Kraków", "DE": "Munich", "ES": "Barcelona"}


def _m(x: float) -> str:
    return f"€{x / 1e6:.1f}M"


def _sm(x: float) -> str:
    return ("+" if x > 0 else "\u2212") + _m(abs(x)) if abs(x) >= 5e4 else "€0.0M"


def _sh(x: float) -> str:
    return "0" if abs(x) < 0.5 else f"{x:+,.0f}".replace("-", "\u2212")


def _n(x: float) -> str:
    return f"{round(x):,}"


def figures() -> dict:
    r = C.REPORTS
    s = pd.read_csv(r / "supply.csv")
    tot = s[s["country"] == "All"].set_index("year")
    y = pd.read_csv(r / "plan_by_year.csv").set_index("year")
    dep = pd.read_csv(r / "plan_by_department.csv").set_index("department")
    hm = pd.read_csv(r / "hire_months.csv")
    sens = pd.read_csv(r / "sensitivity.csv").set_index("lever")
    ret = pd.read_csv(r / "retention_value.csv")
    rdep = pd.read_csv(r / "retention_by_department.csv").set_index("department")
    return {"today": int(dep["today"].sum()), "tot": tot, "years": y, "dep": dep,
            "tight": hm.loc[hm["months"].idxmax()], "sens": sens, "ret": ret, "rdep": rdep}


def build() -> str:
    f = figures()
    tot, y, dep, sens, ret, rdep = f["tot"], f["years"], f["dep"], f["sens"], f["ret"], f["rdep"]
    last, first = C.YEARS[-1], C.YEARS[0]
    hires = y["hires"].sum()
    transition = (y["hiring_cost"] + y["contractor_cost"]).sum()
    base_hires = sens["base_hires"].iloc[0]
    tight = f["tight"]
    tm, ex, gr = sens.loc["hire_months_x"], sens.loc["exit_x"], sens.loc["growth_x"]
    p1 = ret.iloc[0]
    best = rdep["net"].idxmax()
    worst = rdep["net"].idxmin()
    dep_rows = "\n".join(
        f"<tr><td>{html.escape(d)}</td><td>{_n(dep.loc[d, 'today'])}</td><td>{_n(dep.loc[d, f'demand_{last}'])}</td>"
        f"<td>{_n(dep.loc[d, f'supply_{last}'])}</td><td><b>{_n(dep.loc[d, 'hires'])}</b></td>"
        f"<td>{_sm(rdep.loc[d, 'net'])}</td></tr>" for d in C.DEPARTMENTS)
    sens_rows = "\n".join(
        f"<tr><td>{html.escape(row['assumption'])}</td><td>{_sh(row['hires_low'])} / {_sh(row['hires_high'])}</td>"
        f"<td>{_sm(row['cost_low'])} / {_sm(row['cost_high'])}</td></tr>"
        for _, row in sens.sort_values("swing", ascending=False).iterrows())

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Workforce plan FY2027-FY2029 brief</title>
<style>
@page {{ size: A4; margin: 10mm 12mm; }}
:root {{ --ink:#1d1d1f; --soft:#424245; --muted:#6e6e73; --line:#d2d2d7; --wash:#f5f5f7; --accent:#0066cc;
  --flag:#c4000f; --flagwash:#fdeceb; }}
* {{ box-sizing: border-box; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ margin: 0 auto; max-width: 186mm; color: var(--ink); background: #fff;
  font: 9pt/1.34 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }}
header {{ display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid var(--ink);
  padding-bottom: 2mm; margin-bottom: 3mm; }}
h1 {{ font-size: 16pt; margin: 0; letter-spacing: -.01em; }}
.meta {{ color: var(--muted); font-size: 8pt; text-align: right; }}
.kpis {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 2mm; margin-bottom: 2.4mm; }}
.kpi {{ background: var(--wash); border-radius: 2mm; padding: 2mm 2.5mm; }}
.kpi b {{ display: block; font-size: 13pt; letter-spacing: -.01em; }}
.kpi span {{ color: var(--soft); font-size: 7.6pt; }}
h2 {{ font-size: 10.5pt; margin: 2.6mm 0 1mm; display: flex; gap: 2mm; align-items: baseline; }}
h2 .no {{ background: var(--ink); color: #fff; border-radius: 50%; width: 5mm; height: 5mm; font-size: 8pt;
  display: inline-flex; align-items: center; justify-content: center; flex: none; }}
p {{ margin: 0 0 1.3mm; }}
.do {{ border-left: 3px solid var(--accent); padding-left: 2.5mm; }}
.flag {{ background: var(--flagwash); border-left: 3px solid var(--flag); padding: 1.6mm 2.5mm; border-radius: 0 2mm 2mm 0;
  margin-top: 2.4mm; }}
.cols {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; }}
table {{ border-collapse: collapse; width: 100%; font-size: 8.2pt; margin: .8mm 0 1.3mm; }}
th, td {{ padding: .5mm 1.2mm; border-bottom: 1px solid var(--line); text-align: right; }}
th:first-child, td:first-child {{ text-align: left; }}
th {{ color: var(--muted); font-weight: 600; font-size: 7.4pt; }}
.cant {{ background: var(--wash); border-radius: 2mm; padding: 1.6mm 3mm; margin-top: 2.4mm; }}
.cant ul {{ margin: .6mm 0 0; padding-left: 4mm; }}
footer {{ margin-top: 3mm; padding-top: 1.6mm; border-top: 1px solid var(--line); color: var(--muted); font-size: 7.2pt; }}
a {{ color: var(--accent); text-decoration: none; }}
</style>
</head>
<body>
<main>
<header>
  <h1>Workforce plan FY2027-FY2029: four decisions</h1>
  <div class="meta">{f["today"]:,} employees in Milan, Kraków, Munich, Barcelona on 30 June 2026<br>For the budget meeting</div>
</header>

<div class="kpis">
  <div class="kpi"><b>{_n(tot.loc[last, "supply"])}</b><span>of today's staff still here in June 2029 ({_n(tot.loc[last, "low"])}-{_n(tot.loc[last, "high"])})</span></div>
  <div class="kpi"><b>{_n(hires)}</b><span>hires in three years to meet the plan</span></div>
  <div class="kpi"><b>{_n(y.loc[first, "hires"])}</b><span>hires in FY2027 (80% range {_n(y.loc[first, "hires_low"])}-{_n(y.loc[first, "hires_high"])})</span></div>
  <div class="kpi"><b>{_m(transition)}</b><span>recruiting and contractor cover, three years</span></div>
  <div class="kpi"><b>{tight["months"]:.1f} months</b><span>to fill a {html.escape(tight["department"].lower())} post in {COUNTRY[tight["country"]]}</span></div>
</div>

<h2><span class="no">1</span>Approve the hiring envelope by department, on the simulated figure</h2>
<table>
<thead><tr><th>Department</th><th>Today</th><th>Needed June 2029</th><th>Still here June 2029</th><th>Hires, three years</th><th>Net value of one point less attrition</th></tr></thead>
<tbody>
{dep_rows}
</tbody>
</table>
<p>Hires exceed the gap because hires leave too, and the plan solves for the ones who stay. The figure comes from
{C.SIMULATIONS:,} simulations: planned at average supply the same rules need {_n(base_hires)}, because a team that
loses more people than expected must hire and a spare person elsewhere cannot fill it.</p>
<p class="do"><b>Decide:</b> budget {_n(hires)} hires, held by department rather than in one central pool.</p>

<div class="cols">
<section>
<h2><span class="no">2</span>Buy speed where markets are tight</h2>
<p>Time to hire moves the cost more than any other assumption: {_sm(tm["cost_high"])} over three years if every
post takes half as long again to fill, {_sm(tm["cost_low"])} if 30% less, with not one hire more or fewer.
Contractors cover each vacancy while it is open.</p>
<p class="do"><b>Decide:</b> recruiting capacity for {COUNTRY[tight["country"]]}'s {html.escape(tight["department"].lower())}
and the other slow markets before cheaper agencies.</p>
</section>
<section>
<h2><span class="no">3</span>Aim retention where the plan hires</h2>
<p>One point less attrition saves {_n(p1["hires_saved"])} hires and {_m(p1["transition_saved"])}, but
{p1["surplus_change"] / p1["transition_saved"]:.0%} of that returns as staff the plan no longer needs where demand
shrinks. Net, a point is worth {_sm(rdep.loc[best, "net"])} in {html.escape(best)} and {_sm(rdep.loc[worst, "net"])}
in {html.escape(worst)}.</p>
<p class="do"><b>Decide:</b> retention budget to {html.escape(best)} first; in {html.escape(worst)}, plan
redeployment instead.</p>
</section>
</div>

<h2><span class="no">4</span>Challenge the assumptions in this order, and re-score them every quarter</h2>
<table>
<thead><tr><th>Each assumption moved alone, low / high</th><th>Hires, three years</th><th>Recruiting and contractors</th></tr></thead>
<tbody>
{sens_rows}
</tbody>
</table>
<p class="do"><b>Decide:</b> each business head signs the growth drivers with evidence; the exit rate's range is the
swing the backtest saw within one year ({ex["low"]:.2f}-{ex["high"]:.2f} times the base), not a guess. Demand growth
moves hires as much ({_sh(gr["hires_low"])} / {_sh(gr["hires_high"])}) and is the business's to own.</p>

<div class="flag"><b>The range is not a forecast of the market.</b> It covers chance and the rates' own uncertainty.
In the backtest the company total fell outside it, because attrition rose within the year: re-run the plan each
quarter against actual exits.</div>

<div class="cant"><b>What the plan cannot say</b>
<ul>
<li>Whether departments really differ in attrition: one year of history could not tell them apart from noise.</li>
<li>The value of experience: retention figures count recruiting and contractor cost only, so they are a floor.</li>
<li>How staff over demand can be reduced: the plan carries them until they leave; any reduction needs local legal advice.</li>
</ul></div>

<footer>Synthetic data, generated with a fixed seed. Full report, Excel model, scenario tool, method and templates:
<a href="{SITE}">{SITE.removeprefix("https://")}</a> · github.com/D0M3N1C0X/strategic-workforce-plan. Not advice.</footer>
</main>
</body>
</html>
"""
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    return page


if __name__ == "__main__":
    build()
