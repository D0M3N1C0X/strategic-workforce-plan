"""
Proves the workbook's formulas reproduce the Python engine (engine.py).

openpyxl writes formulas without results, so a spreadsheet engine calculates them first:

    python src/recalc_libreoffice.py deliverables/strategic_workforce_plan.xlsx build/
    python src/check_workbook.py build/strategic_workforce_plan.xlsx

The check fails on any formula error anywhere in the workbook, and on any row of the Reconciliation sheet that does
not match.
"""
import sys
from pathlib import Path

import excel_twin as et
from excel_twin import values_from_formulas, values_from_saved  # noqa: F401  (used by the tests)
from excel_twin.reconcile import Layout

LAYOUT = Layout()


def check(values: dict, n_checks: int) -> int:
    report = et.check(values, n_checks, LAYOUT)
    report.print()
    return 0 if report.ok else 1


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: check_workbook.py RECALCULATED_WORKBOOK")
    values = values_from_saved(Path(sys.argv[1]))
    n = sum(1 for (s, r) in values if s.upper() == "RECONCILIATION" and r.startswith("B")
            and r[1:].isdigit() and int(r[1:]) >= LAYOUT.first_row)
    return check(values, n)


if __name__ == "__main__":
    sys.exit(main())
