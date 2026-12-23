// Recomputes with web/velatura/engine.js every case the Python engine computed (tests/fixtures/js_vectors.json) and exits
// with 1 at the first difference.
import { readFileSync } from "node:fs";
import { run } from "../../web/velatura/engine.js";

const inp = JSON.parse(readFileSync(new URL("../../web/velatura/inputs.json", import.meta.url)));
const V = JSON.parse(readFileSync(new URL("../fixtures/js_vectors.json", import.meta.url)));
const close = (a, b) => Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(b));
let checks = 0, failures = 0;
const expect = (ok, what) => { checks++; if (!ok) { failures++; if (failures <= 20) console.error("difference:", what); } };
for (const c of V.cases) {
  const r = run(inp, c.levers);
  c.years.forEach((y, k) => { for (const [f, v] of Object.entries(y)) if (f !== "year") expect(close(r.years[k][f], v), `${c.name} ${y.year} ${f}: ${r.years[k][f]} vs ${v}`); });
  for (const s of ["supply", "demand", "hires"]) c[s].forEach((row, k) => row.forEach((v, i) => expect(close(r[s][k][i], v), `${c.name} ${s} ${k} ${i}`)));
}
console.log(`${checks - failures} of ${checks} values match in ${V.cases.length} scenarios`);
process.exit(failures ? 1 : 0);
