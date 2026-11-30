"""
Everything in one command, deterministic:

    python src/run_all.py

source file -> supply (backtest, projection) -> report.
"""
import time

import build_report
import config as C
import demand
import skills
import supply


def main() -> None:
    start = time.perf_counter()
    b = supply.backtest()
    d = demand.plan()
    p = d["supply"]
    C.REPORTS.mkdir(exist_ok=True)
    p["supply"].round(2).to_csv(C.REPORTS / "supply.csv", index=False)
    pd_rows = [{"rule": k, **v} for k, v in b["methods"].items()]
    import pandas as pd
    pd.DataFrame(pd_rows).round(6).to_csv(C.REPORTS / "backtest.csv", index=False)
    d["hire_months"].to_csv(C.REPORTS / "hire_months.csv", index=False)
    d["years"].round(2).to_csv(C.REPORTS / "plan_by_year.csv", index=False)
    d["by_department"].round(2).to_csv(C.REPORTS / "plan_by_department.csv")
    sk = skills.run(d)
    sk["moves"].round(4).to_csv(C.REPORTS / "moves.csv", index=False)
    sk["sensitivity"].round(4).to_csv(C.REPORTS / "moves_by_threshold.csv", index=False)
    build_report.write(b, p, d, sk)
    print(f"supply -> reports/supply.csv; backtest -> reports/backtest.csv; report -> reports/plan.md "
          f"({time.perf_counter() - start:.1f}s)")


if __name__ == "__main__":
    main()
