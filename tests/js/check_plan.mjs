// Recomputes with web/plan.js every case company_plan.py computed (tests/fixtures/plan_vectors.json) and exits with 1
// at the first difference. The sample company is read from its file, as the page does.
import { readFileSync } from "node:fs";
import { run, suggest, rates, backtest, addMonths } from "../../web/plan.js";
import { matchColumns, parseCsv } from "../../web/design/table.js";
import { FIELDS, readPeople } from "../../web/staff.js";

const read = (p) => readFileSync(new URL(p, import.meta.url), "utf8"), V = JSON.parse(read("../fixtures/plan_vectors.json"));
const file = parseCsv(read("../../web/sample_staff.csv"), FIELDS), { rules } = JSON.parse(read("../../web/budget/tool.json"));
let checks = 0, failures = 0;
const fail = (what) => { failures++; if (failures <= 20) console.error("difference:", what); };
function same(a, b, where) {
  if (typeof b === "number") { checks++; if (!(Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(b)))) fail(`${where}: ${a} vs ${b}`); }
  else if (b && typeof b === "object") { if (Array.isArray(b)) { checks++; if (a?.length !== b.length) fail(`${where}: ${a?.length} items vs ${b.length}`); } for (const k of Object.keys(b)) same(a?.[k], b[k], `${where}.${k}`); }
  else { checks++; if (a !== b) fail(`${where}: ${a} vs ${b}`); }
}
for (const c of V.cases) {
  let all = c.people;
  if (!all) {
    const m = { ...matchColumns(file.headers, FIELDS).mapping, base_salary: undefined };
    const r = readPeople(file, m, { snapshot: c.how.snapshot, split: "", country: "IT", rules, own: {}, flat: {}, eurPln: 4.2, ages: {}, multiplier: 1 });
    if (r.issues.some((i) => i.level === "stop")) fail(`${c.name}: the sample file has errors`);
    all = [...r.people, ...r.leavers];
  }
  const now = all.filter((p) => !(p.exit && p.exit <= c.how.snapshot)), r = run(now, c.how, c.plan);
  const ideas = suggest(now, c.how, c.plan, ["site", "retrain", "abroad"], c.accept, c.split);
  same(rates(all, addMonths(c.how.snapshot, -12), c.how.snapshot, c.how), c.rates, `${c.name} rates`);
  same(backtest(all, c.how), c.backtest, `${c.name} backtest`);
  same(ideas, c.suggest, `${c.name} suggestions`);
  same(r.years, c.years, `${c.name} years`);
  same(run(now, c.how, { ...c.plan, moves: [...c.plan.moves, ...ideas] }).years, c.with_moves, `${c.name} with moves`);
  same(r.need, c.need, `${c.name} need`);
  same(r.head, c.head, `${c.name} head`);
  same(r.done, c.done, `${c.name} moves`);
  same(r.units.map((u) => u.cost), c.costs, `${c.name} costs`);
}
console.log(`${checks - failures} of ${checks} values match in ${V.cases.length} plans`);
process.exit(failures ? 1 : 0);
