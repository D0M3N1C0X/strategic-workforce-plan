"""
The plan as a live Excel model: deliverables/strategic_workforce_plan.xlsx.

Every number on Supply, Demand, Hires and Summary is a formula on the Drivers and Cells sheets, in the same order of
operations as engine.py, so the Reconciliation sheet can check each against Python. Yellow cells are the levers a
planner changes; blue cells are inputs from the pipeline; black cells are formulas.
"""
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as col

import config as C
import engine
from deterministic import normalise

OUTPUT = C.ROOT / "deliverables" / "strategic_workforce_plan.xlsx"
FONT = "Arial"
BLUE, INK, MUTED, WHITE = "0000FF", "1B2430", "5F6B7A", "FFFFFF"
HEADER = PatternFill("solid", fgColor="1F3A5F")
YELLOW = PatternFill("solid", fgColor="FFF4C2")
GREEN_FILL, RED_FILL = PatternFill("solid", fgColor="D9F2E3"), PatternFill("solid", fgColor="F8D7DA")
NUM2, NUM4, PCT = "#,##0.00", "0.0000", "0.00%"
FIRST = 6                     # first data row on the per-cell sheets


def put(ws, ref, value, *, color=INK, bold=False, italic=False, size=10, fmt=None, fill=None, wrap=False) -> None:
    c = ws[ref]
    c.value = value
    c.font = Font(name=FONT, color=color, bold=bold, italic=italic, size=size)
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    if wrap:
        c.alignment = Alignment(wrap_text=True, vertical="top")


def header(ws, row: int, labels: list[str], height: int = 32) -> None:
    for i, label in enumerate(labels, start=1):
        c = ws.cell(row=row, column=i, value=label)
        c.font = Font(name=FONT, color=WHITE, bold=True)
        c.fill = HEADER
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = height


def title(ws, text: str, sub: str) -> None:
    put(ws, "A1", text, bold=True, size=14)
    put(ws, "A2", sub, color=MUTED, italic=True)


def widths(ws, spec: dict) -> None:
    for k, v in spec.items():
        ws.column_dimensions[k].width = v


class Model:
    def __init__(self, inp: dict, res: dict):
        self.inp, self.res = inp, res
        self.wb = Workbook()
        self.checks: list[tuple] = []
        self.n = len(inp["cells"])
        self.last = FIRST + self.n - 1

    def check(self, area: str, item: str, value: float, ref: str) -> None:
        self.checks.append((area, item, float(value), ref))

    def rng(self, sheet: str, column: str) -> str:
        return f"'{sheet}'!${column}${FIRST}:${column}${self.last}"

    # ---- Drivers --------------------------------------------------------------------------------------------------
    def drivers(self, ws) -> None:
        inp = self.inp
        title(ws, "Drivers", "Yellow: levers to change. Blue: estimated from FY2026 or taken from workforce-cost-model.")
        widths(ws, {"A": 46, "B": 14, "C": 4, "D": 22, "E": 14, "F": 14, "G": 14, "H": 14})
        self.D = {}
        rows = [("exit_x", "Exit rates, times", 1.0, "0.00", YELLOW),
                ("growth_x", "Volume growth after FY2027, times", 1.0, "0.00", YELLOW),
                ("automation", "Customer Service L1-L2 automation, a year", C.AUTOMATION["rate"], PCT, YELLOW),
                ("hire_months_x", "Time to hire, times", 1.0, "0.00", YELLOW),
                ("premium", "Contractor cost, times the loaded cost", C.CONTRACTOR_PREMIUM, "0.00", YELLOW),
                ("base", "Exit hazard a year, baseline (FY2026)", inp["base_exit"], "0.000000", None),
                ("m0", "Exit multiplier in year one, under six months", inp["band_multiplier"][0], "0.000000", None),
                ("m1", "Exit multiplier in year one, six to twelve months", inp["band_multiplier"][1], "0.000000", None),
                ("m2", "Exit multiplier in year one, a year or more", inp["band_multiplier"][2], "0.000000", None),
                ("mh", "A new hire's average multiplier over the first year", inp["hire_first_multiplier"], "0.000000",
                 None),
                ("hr_ratio", "HR staff per other employee, kept", inp["hr_ratio"], "0.000000", None)]
        for i, (key, label, value, fmt, fill) in enumerate(rows, start=4):
            put(ws, f"A{i}", label)
            put(ws, f"B{i}", value, color=BLUE, fmt=fmt, fill=fill)
            self.D[key] = f"Drivers!$B${i}"
        r = 4 + len(rows) + 1
        put(ws, f"A{r}", "Derived", bold=True)
        put(ws, f"A{r + 1}", "Exit hazard a year, with the lever")
        put(ws, f"B{r + 1}", f"={self.D['base']}*{self.D['exit_x']}", fmt="0.000000")
        self.D["h"] = f"Drivers!$B${r + 1}"
        for j in range(3):
            put(ws, f"A{r + 2 + j}", f"A hire still here after {j + 1} year{'s' if j else ''}")
            put(ws, f"B{r + 2 + j}", f"=EXP(-{self.D['h']}*({self.D['mh']}+{j}))", fmt="0.000000")
            self.D[f"s{j + 1}"] = f"Drivers!$B${r + 2 + j}"
            self.check("Drivers", f"hire survival, {j + 1} year(s)", self.res["survival"][j], f"Drivers!B{r + 2 + j}")
        # by level and by department
        put(ws, "D3", "By level", bold=True)
        for j, h_ in enumerate(["Level", "Promotion hazard"]):
            c = ws.cell(row=4, column=4 + j, value=h_)
            c.font = Font(name=FONT, color=WHITE, bold=True)
            c.fill = HEADER
        for i, lv in enumerate(C.LEVELS, start=5):
            put(ws, f"D{i}", lv, color=BLUE)
            put(ws, f"E{i}", inp["promotion"][lv], color=BLUE, fmt="0.000000")
        self.D["lv"], self.D["promo"] = "Drivers!$D$5:$D$10", "Drivers!$E$5:$E$10"
        put(ws, "D13", "By department", bold=True)
        for j, h in enumerate(["Department", "FY2027 plan", "Volume a year", "Productivity a year"]):
            c = ws.cell(row=14, column=4 + j, value=h)
            c.font = Font(name=FONT, color=WHITE, bold=True)
            c.fill = HEADER
        for i, dep in enumerate(C.DEPARTMENTS, start=15):
            put(ws, f"D{i}", dep, color=BLUE)
            put(ws, f"E{i}", inp["plan_target"][dep], color=BLUE, fmt=PCT)
            put(ws, f"F{i}", inp["volume"][dep], color=BLUE, fmt=PCT)
            put(ws, f"G{i}", inp["productivity"][dep], color=BLUE, fmt=PCT)
        self.D.update({"dep": "Drivers!$D$15:$D$20", "plan": "Drivers!$E$15:$E$20", "vol": "Drivers!$F$15:$F$20",
                       "prod": "Drivers!$G$15:$G$20"})
        put(ws, "D23", "By country", bold=True)
        for j, h in enumerate(["Country", "Cost per hire, EUR"]):
            c = ws.cell(row=24, column=4 + j, value=h)
            c.font = Font(name=FONT, color=WHITE, bold=True)
            c.fill = HEADER
        for i, c in enumerate(C.COUNTRIES, start=25):
            put(ws, f"D{i}", c, color=BLUE)
            put(ws, f"E{i}", inp["cost_per_hire"][c], color=BLUE, fmt="#,##0")
        self.D.update({"cty": "Drivers!$D$25:$D$28", "cph": "Drivers!$E$25:$E$28"})

    # ---- Cells -----------------------------------------------------------------------------------------------------
    def cells(self, ws) -> None:
        title(ws, "Cells: today's staff, by country, department and level",
              "From the source file at its pinned checksum: staff by tenure band, expected retirements (statutory "
              "pension ages), loaded cost (workforce-cost-model's rules) and time to hire (Eurostat vacancy rates).")
        header(ws, FIRST - 1, ["Country", "Department", "Level", "Today", "Under 6 months", "6-12 months",
                               "A year or more", "Retire FY2027", "Retire FY2028", "Retire FY2029",
                               "Loaded cost, EUR", "Months to hire", "HR share", "Row of the level below"])
        widths(ws, {**{col(k): 12 for k in range(1, 15)}, "B": 18})
        index = {(c["country"], c["department"], c["level"]): FIRST + i for i, c in enumerate(self.inp["cells"])}
        for i, c in enumerate(self.inp["cells"]):
            r = FIRST + i
            for letter, v in zip("ABC", (c["country"], c["department"], c["level"]), strict=True):
                put(ws, f"{letter}{r}", v, color=BLUE)
            put(ws, f"D{r}", c["today"], color=BLUE)
            for letter, v in zip("EFG", c["bands"], strict=True):
                put(ws, f"{letter}{r}", v, color=BLUE)
            for letter, v in zip("HIJ", c["retirements"], strict=True):
                put(ws, f"{letter}{r}", v, color=BLUE, fmt=NUM4)
            put(ws, f"K{r}", c["cost"], color=BLUE, fmt=NUM2)
            put(ws, f"L{r}", c["hire_months"], color=BLUE, fmt=NUM4)
            put(ws, f"M{r}", self.inp["hr_share"][i], color=BLUE, fmt="0.000000")
            k = C.LEVELS.index(c["level"])
            below = index.get((c["country"], c["department"], C.LEVELS[k - 1])) if k else None
            put(ws, f"N{r}", below if below else "", color=BLUE)
        ws.freeze_panes = f"D{FIRST}"

    # ---- Supply ----------------------------------------------------------------------------------------------------
    def supply(self, ws) -> None:
        D = self.D
        title(ws, "Supply: today's staff still here, cell by cell",
              "Exits and promotions compete: P(exit) = he/(he+hp) x (1-EXP(-(he+hp))). Year one keeps the tenure "
              "bands; promoted people move up one level; retirements leave.")
        header(ws, FIRST - 1, ["Country", "Department", "Level", "Promotion hazard", "Stay, under 6 months",
                               "Stay, 6-12 months", "Stay, a year or more", "Promoted out FY2027", "FY2027",
                               "P(exit) later", "P(promotion) later", "Promoted out FY2028", "FY2028",
                               "Promoted out FY2029", "FY2029"])
        widths(ws, {**{col(k): 13 for k in range(1, 16)}, "B": 18})
        h = D["h"]
        for i in range(self.n):
            r = FIRST + i
            for letter in "ABC":
                put(ws, f"{letter}{r}", f"=Cells!{letter}{r}")
            put(ws, f"D{r}", f"=INDEX({D['promo']},MATCH(C{r},{D['lv']},0))", fmt="0.000000")
            stays, outs = [], []
            for b, (letter, band) in enumerate(zip("EFG", "EFG", strict=True)):
                he = f"{h}*{D[f'm{b}']}"
                tot = f"({he}+D{r})"
                pe = f"IF({tot}>0,{he}/{tot}*(1-EXP(-{tot})),0)"
                pp = f"IF({tot}>0,D{r}/{tot}*(1-EXP(-{tot})),0)"
                put(ws, f"{letter}{r}", f"=Cells!{band}{r}*(1-{pe}-{pp})", fmt=NUM4)
                stays.append(f"{letter}{r}")
                outs.append(f"Cells!{band}{r}*{pp}")
            put(ws, f"H{r}", "=" + "+".join(outs), fmt=NUM4)
            inflow = lambda c_, r=r: f'IF(Cells!N{r}="",0,INDEX(${c_}:${c_},Cells!N{r}))'
            top = f'IF(C{r}="{C.LEVELS[-1]}",H{r},0)'
            put(ws, f"I{r}", f"=MAX(0,E{r}+F{r}+G{r}+{top}+{inflow('H')}-Cells!H{r})", fmt=NUM4)
            tot = f"({h}+D{r})"
            put(ws, f"J{r}", f"=IF({tot}>0,{h}/{tot}*(1-EXP(-{tot})),0)", fmt="0.000000")
            put(ws, f"K{r}", f"=IF({tot}>0,D{r}/{tot}*(1-EXP(-{tot})),0)", fmt="0.000000")
            put(ws, f"L{r}", f"=I{r}*K{r}", fmt=NUM4)
            top = f'IF(C{r}="{C.LEVELS[-1]}",L{r},0)'
            put(ws, f"M{r}", f"=MAX(0,I{r}*(1-J{r}-K{r})+{top}+{inflow('L')}-Cells!I{r})", fmt=NUM4)
            put(ws, f"N{r}", f"=M{r}*K{r}", fmt=NUM4)
            top = f'IF(C{r}="{C.LEVELS[-1]}",N{r},0)'
            put(ws, f"O{r}", f"=MAX(0,M{r}*(1-J{r}-K{r})+{top}+{inflow('N')}-Cells!J{r})", fmt=NUM4)
            for k, letter in enumerate("IMO"):
                if i % 3 == 0 or k == 2:
                    self.check("Supply", f"row {r} {C.YEARS[k]}", self.res["supply"][k][i], f"Supply!{letter}{r}")
        ws.freeze_panes = f"D{FIRST}"

    # ---- Demand ----------------------------------------------------------------------------------------------------
    def demand(self, ws) -> None:
        D = self.D
        title(ws, "Demand: the headcount the business needs",
              "FY2027: workforce-cost-model's plan by department. Later: volume growth (times the lever) over "
              "productivity, automation of Customer Service L1-L2; HR keeps its ratio to everyone else.")
        header(ws, FIRST - 1, ["Country", "Department", "Level", "FY2027", "FY2028 before HR", "FY2028",
                               "FY2029 before HR", "FY2029"])
        widths(ws, {**{col(k): 14 for k in range(1, 9)}, "B": 18})
        dep = f"INDEX({D['dep']},MATCH(B{{r}},{D['dep']},0))"
        for i in range(self.n):
            r = FIRST + i
            for letter in "ABC":
                put(ws, f"{letter}{r}", f"=Cells!{letter}{r}")
            look = lambda name, r=r: f"INDEX({D[name]},MATCH(B{r},{D['dep']},0))"
            put(ws, f"D{r}", f"=Cells!D{r}*(1+{look('plan')})", fmt=NUM4)
            grow = f"(1+{look('vol')}*{D['growth_x']})/(1+{look('prod')})"
            auto = (f'IF(AND(B{r}="{C.AUTOMATION["department"]}",OR(C{r}="{C.AUTOMATION["levels"][0]}",'
                    f'C{r}="{C.AUTOMATION["levels"][1]}")),1-{D["automation"]},1)')
            for pre, prev, fin in (("E", "D", "F"), ("G", "F", "H")):
                put(ws, f"{pre}{r}", f"={prev}{r}*{grow}*{auto}", fmt=NUM4)
                rest = f'SUMIFS(${pre}${FIRST}:${pre}${self.last},$B${FIRST}:$B${self.last},"<>{C.RATIO_DEPARTMENT}")'
                put(ws, f"{fin}{r}", f'=IF(B{r}="{C.RATIO_DEPARTMENT}",Cells!M{r}*{D["hr_ratio"]}*{rest},{pre}{r})',
                    fmt=NUM4)
            for k, letter in enumerate("DFH"):
                if i % 3 == 1 or k == 2:
                    self.check("Demand", f"row {r} {C.YEARS[k]}", self.res["demand"][k][i], f"Demand!{letter}{r}")
        del dep
        ws.freeze_panes = f"D{FIRST}"

    # ---- Hires and cost --------------------------------------------------------------------------------------------
    def hires(self, ws) -> None:
        D = self.D
        title(ws, "Hires and cost: closing the gap",
              "Hires so that supply plus surviving hires meets demand; none where supply covers it. Cost with "
              "workforce-cost-model's rules (loaded cost per head on Cells).")
        heads = ["Country", "Department", "Level"]
        for y in C.YEARS:
            heads += [f"Hires {y}", f"Headcount {y}", f"Over demand {y}"]
        heads += ["Cost per hire", "Contractor cost per hire"]
        header(ws, FIRST - 1, heads)
        widths(ws, {**{col(k): 13 for k in range(1, len(heads) + 1)}, "B": 18})
        for i in range(self.n):
            r = FIRST + i
            for letter in "ABC":
                put(ws, f"{letter}{r}", f"=Cells!{letter}{r}")
            sup, dem = ("Supply!I", "Supply!M", "Supply!O"), ("Demand!D", "Demand!F", "Demand!H")
            hcol, headc, overc = ("D", "G", "J"), ("E", "H", "K"), ("F", "I", "L")
            for k in range(3):
                kept = "".join(f"-{hcol[j]}{r}*{D[f's{k - j + 1}']}" for j in range(k))
                put(ws, f"{hcol[k]}{r}", f"=MAX(0,({dem[k]}{r}-{sup[k]}{r}{kept})/{D['s1']})", fmt=NUM4)
                kept_all = "+".join(f"{hcol[j]}{r}*{D[f's{k - j + 1}']}" for j in range(k + 1))
                put(ws, f"{headc[k]}{r}", f"={sup[k]}{r}+{kept_all}", fmt=NUM4)
                put(ws, f"{overc[k]}{r}", f"=MAX(0,{headc[k]}{r}-{dem[k]}{r})", fmt=NUM4)
                if i % 3 == 2 or k == 2:
                    self.check("Hires", f"row {r} {C.YEARS[k]}", self.res["hires"][k][i], f"Hires!{hcol[k]}{r}")
            put(ws, f"M{r}", f"=INDEX({D['cph']},MATCH(A{r},{D['cty']},0))", fmt="#,##0")
            put(ws, f"N{r}", f"=Cells!L{r}*{D['hire_months_x']}/12*Cells!K{r}*{D['premium']}", fmt=NUM2)
        ws.freeze_panes = f"D{FIRST}"

    def summary(self, ws) -> None:
        title(ws, "Summary: the plan by year, in expected values",
              "Totals of the cell sheets. Change a yellow cell on Drivers and the whole plan follows.")
        header(ws, 4, ["Year to 30 June", "Today's staff still here", "Demand", "Hires", "Headcount",
                       "Over demand", "People cost", "Recruiting", "Contractors", "Staff over demand, cost"])
        widths(ws, {col(k): 16 for k in range(1, 11)})
        rng = lambda s, c: f"'{s}'!{c}{FIRST}:{c}{self.last}"
        K = rng("Cells", "K")
        for k, y in enumerate(C.YEARS):
            r = 5 + k
            sup, dem = "IMO"[k], "DFH"[k]
            hc, head, over = "DGJ"[k], "EHK"[k], "FIL"[k]
            put(ws, f"A{r}", y)
            put(ws, f"B{r}", f"=SUM({rng('Supply', sup)})", fmt=NUM2)
            put(ws, f"C{r}", f"=SUM({rng('Demand', dem)})", fmt=NUM2)
            put(ws, f"D{r}", f"=SUM({rng('Hires', hc)})", fmt=NUM2)
            put(ws, f"E{r}", f"=SUM({rng('Hires', head)})", fmt=NUM2)
            put(ws, f"F{r}", f"=SUM({rng('Hires', over)})", fmt=NUM2)
            put(ws, f"G{r}", f"=SUMPRODUCT({rng('Hires', head)},{K})", fmt="#,##0")
            put(ws, f"H{r}", f"=SUMPRODUCT({rng('Hires', hc)},{rng('Hires', 'M')})", fmt="#,##0")
            put(ws, f"I{r}", f"=SUMPRODUCT({rng('Hires', hc)},{rng('Hires', 'N')})", fmt="#,##0")
            put(ws, f"J{r}", f"=SUMPRODUCT({rng('Hires', over)},{K})", fmt="#,##0")
            y_ = self.res["years"][k]
            for letter, key in zip("BCDEFGHIJ", ("supply", "demand", "hires", "headcount", "surplus", "people_cost",
                                                 "hiring_cost", "contractor_cost", "surplus_cost"), strict=True):
                self.check("Summary", f"{y} {key}", y_[key], f"Summary!{letter}{r}")

    def reconciliation(self, ws) -> None:
        title(ws, "Reconciliation: the workbook's formulas against Python",
              "Column D is written by src/build_workbook.py from engine.py; column E is the formula.")
        widths(ws, {"A": 12, "B": 40, "C": 3, "D": 18, "E": 18, "F": 14, "G": 8})
        header(ws, 6, ["Sheet", "Item", "", "Python", "Workbook", "Difference", "Match"])
        first, last = 7, 6 + len(self.checks)
        put(ws, "B3", (f'=IF(COUNTIF(G{first}:G{last},"No")=0,"All "&COUNTA(B{first}:B{last})&" checks match",'
                       f'COUNTIF(G{first}:G{last},"No")&" of "&COUNTA(B{first}:B{last})&" checks do not match")'),
            bold=True, size=12)
        for r, (area, item, value, ref) in enumerate(self.checks, start=first):
            put(ws, f"A{r}", area)
            put(ws, f"B{r}", item)
            put(ws, f"D{r}", value, color=BLUE, fmt="0.000000")
            put(ws, f"E{r}", f"={ref}", fmt="0.000000")
            put(ws, f"F{r}", f"=E{r}-D{r}", fmt="0.0E+00")
            put(ws, f"G{r}", f'=IF(ABS(E{r}-D{r})<=1E-9*MAX(1,ABS(D{r})),"Yes","No")')
        for text, fill in (("Yes", GREEN_FILL), ("No", RED_FILL)):
            ws.conditional_formatting.add(f"G{first}:G{last}", CellIsRule(operator="equal", formula=[f'"{text}"'],
                                                                           fill=fill))
        ws.freeze_panes = "A7"

    def readme(self, ws, names: list[str]) -> None:
        widths(ws, {"A": 3, "B": 22, "C": 100})
        put(ws, "B2", "Strategic workforce plan, FY2027-FY2029", bold=True, size=18)
        put(ws, "B3", "The portfolio's employer in Milan, Kraków, Munich and Barcelona: supply, demand, hires and "
            "cost, in expected values. Synthetic data; not advice.", color=MUTED, size=12)
        text = {"Summary": "The plan by year: supply, demand, hires, headcount and what it costs.",
                "Drivers": "The levers (yellow) and the rates estimated from FY2026.",
                "Cells": "Today's staff by country, department and level, with retirements, cost and time to hire.",
                "Supply": "Today's staff still here each year, with exits, promotions and retirements.",
                "Demand": "The headcount needed: workforce-cost-model's FY2027 plan, then the business drivers.",
                "Hires": "The hires that close the gap, the headcount after them and staff over demand.",
                "Reconciliation": "Every result checked against the Python engine."}
        put(ws, "B5", "Sheets", bold=True, size=11)
        for i, n in enumerate(names[1:], start=6):
            put(ws, f"B{i}", n)
            put(ws, f"C{i}", text[n])
        r = 6 + len(names)
        put(ws, f"B{r}", "Expected values", bold=True, size=11)
        put(ws, f"C{r}", "The report's figures come from 2,000 simulations; this model follows expected numbers with "
            "the same rules. Supply agrees to about one person; hires here are fewer, because a cell with people to "
            "spare cannot lend them to one that is short: the report calls the difference the cost of uncertainty.",
            wrap=True)
        ws.row_dimensions[r].height = 48

    def build(self, path: Path) -> None:
        names = ["Read me", "Summary", "Drivers", "Cells", "Supply", "Demand", "Hires", "Reconciliation"]
        self.wb.active.title = names[0]
        for n in names[1:]:
            self.wb.create_sheet(n)
        self.drivers(self.wb["Drivers"])
        self.cells(self.wb["Cells"])
        self.supply(self.wb["Supply"])
        self.demand(self.wb["Demand"])
        self.hires(self.wb["Hires"])
        self.summary(self.wb["Summary"])
        self.reconciliation(self.wb["Reconciliation"])
        self.readme(self.wb["Read me"], names)
        for ws in self.wb.worksheets:
            ws.sheet_view.showGridLines = False
        self.wb.calculation.fullCalcOnLoad = True
        self.wb.properties.creator = "Domenico Perroni"
        self.wb.properties.title = "Strategic workforce plan"
        self.wb.properties.created = self.wb.properties.modified = datetime(2026, 1, 1)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.wb.save(path)
        normalise(path)


def build(inp: dict, path: Path = OUTPUT) -> Model:
    m = Model(inp, engine.run(inp))
    m.build(path)
    return m


if __name__ == "__main__":
    import demand
    m = build(engine.inputs(demand.plan(200)))
    print(f"workbook: {len(m.checks)} checks -> {OUTPUT.relative_to(C.ROOT)}")
