"""
Everything in one command, deterministic:

    python src/run_all.py

source file -> supply (backtest, projection) -> report.
"""
import json
import time

import bench
import build_brief
import build_report
import build_tool
import build_workbook
import config as C
import demand
import engine
import report_html
import sensitivity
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
    sk["reskilling"].round(4).to_csv(C.REPORTS / "reskilling.csv", index=False)
    sk["pools"].round(4).to_csv(C.REPORTS / "talent_pools.csv", index=False)
    sk["titles"].to_csv(C.REPORTS / "job_titles_esco.csv", index=False)
    inp = engine.inputs(d)
    engine.write_inputs(engine.web_inputs(inp), C.ROOT / "web" / "velatura" / "inputs.json")
    (C.ROOT / "tests" / "fixtures" / "js_vectors.json").write_text(json.dumps(engine.vectors(inp)) + "\n",
                                                                   encoding="utf-8")
    wb = build_workbook.build(inp)
    ex = engine.run(inp)
    build_tool.main(ex, inp)
    sv = sensitivity.run(inp, b)
    sv["tornado"].round(4).to_csv(C.REPORTS / "sensitivity.csv", index=False)
    sv["retention"].round(6).to_csv(C.REPORTS / "retention_value.csv", index=False)
    sv["by_department"].round(2).to_csv(C.REPORTS / "retention_by_department.csv", index=False)
    br = bench.run(d, inp, ex)
    bt = bench.bench_targets(d, inp, ex)
    pd.concat([v["units"].assign(readiness=k) for k, v in br.items()]).round(4).to_csv(C.REPORTS / "bench.csv",
                                                                                       index=False)
    bt.round(4).to_csv(C.REPORTS / "bench_targets.csv", index=False)
    bn = {"run": br, "targets": bt, "value": bench.value(br["strict"]["units"], inp),
          "women": bench.women(br["strict"]["setup"])}
    build_report.write(b, p, d, sk, ex, len(wb.checks), sv, bn)
    report_html.build()
    build_brief.build()
    print(f"workbook -> deliverables/strategic_workforce_plan.xlsx ({len(wb.checks)} checks); "
          f"web/velatura/inputs.json; report -> reports/plan.md, reports/index.html "
          f"({time.perf_counter() - start:.1f}s)")


if __name__ == "__main__":
    main()
