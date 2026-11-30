"""
Everything in one command, deterministic:

    python src/run_all.py

source file -> supply (backtest, projection) -> report.
"""
import time

import build_report
import config as C
import supply


def main() -> None:
    start = time.perf_counter()
    b = supply.backtest()
    p = supply.project()
    C.REPORTS.mkdir(exist_ok=True)
    p["supply"].round(2).to_csv(C.REPORTS / "supply.csv", index=False)
    pd_rows = [{"rule": k, **v} for k, v in b["methods"].items()]
    import pandas as pd
    pd.DataFrame(pd_rows).round(6).to_csv(C.REPORTS / "backtest.csv", index=False)
    build_report.write(b, p)
    print(f"supply -> reports/supply.csv; backtest -> reports/backtest.csv; report -> reports/plan.md "
          f"({time.perf_counter() - start:.1f}s)")


if __name__ == "__main__":
    main()
