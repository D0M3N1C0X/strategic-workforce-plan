// The plan in expected values: a line-by-line twin of src/engine.py. tests/js/check_engine.mjs recomputes every case
// Python computed and fails at the first difference.
export const YEARS = ["FY2027", "FY2028", "FY2029"];
export const LEVELS = ["L1", "L2", "L3", "L4", "L5", "L6"];
export const LEVERS = { exit_x: 1, growth_x: 1, automation: 0.08, hire_months_x: 1, premium: 1.4 };

export function competing(he, hp) {
  const total = he + hp;
  if (total <= 0) return [0, 0];
  const happen = 1 - Math.exp(-total);
  return [he / total * happen, hp / total * happen];
}

export function run(inp, levers = {}) {
  const lv = { ...LEVERS, ...inp.levers, ...levers };
  const cells = inp.cells, n = cells.length;
  const key = (c, d, l) => `${c}|${d}|${l}`;
  const index = new Map(cells.map((c, i) => [key(c.country, c.department, c.level), i]));
  const up = cells.map((c) => index.get(key(c.country, c.department, LEVELS[Math.min(LEVELS.indexOf(c.level) + 1, 5)])));
  const base = inp.base_exit * lv.exit_x;
  const supply = [];
  const s0 = new Array(n).fill(0);
  cells.forEach((c, i) => {
    const hp = inp.promotion[c.level];
    c.bands.forEach((count, b) => {
      const [pe, pp] = competing(base * inp.band_multiplier[b], hp);
      s0[i] += count * (1 - pe - pp);
      if (up[i] !== i) s0[up[i]] += count * pp; else s0[i] += count * pp;
    });
  });
  supply.push(s0.map((v, i) => Math.max(0, v - cells[i].retirements[0])));
  for (let k = 1; k < YEARS.length; k++) {
    const prev = supply[supply.length - 1], nxt = new Array(n).fill(0);
    cells.forEach((c, i) => {
      const [pe, pp] = competing(base, inp.promotion[c.level]);
      nxt[i] += prev[i] * (1 - pe - pp);
      if (up[i] !== i) nxt[up[i]] += prev[i] * pp; else nxt[i] += prev[i] * pp;
    });
    supply.push(nxt.map((v, i) => Math.max(0, v - cells[i].retirements[k])));
  }
  const demand = [cells.map((c) => c.today * (1 + inp.plan_target[c.department]))];
  const hr = cells.map((c) => c.department === inp.ratio_department);
  for (let k = 1; k < YEARS.length; k++) {
    const prev = demand[demand.length - 1];
    let d = cells.map((c, i) => {
      const dep = c.department;
      const g = (1 + inp.volume[dep] * lv.growth_x) / (1 + inp.productivity[dep]);
      const auto = dep === inp.automation_department && inp.automation_levels.includes(c.level) ? 1 - lv.automation : 1;
      return prev[i] * g * auto;
    });
    let rest = 0;
    for (let i = 0; i < n; i++) if (!hr[i]) rest += d[i];
    d = d.map((v, i) => (hr[i] ? inp.hr_share[i] * inp.hr_ratio * rest : v));
    demand.push(d);
  }
  const surv = YEARS.map((_, j) => Math.exp(-base * (inp.hire_first_multiplier + j)));
  const hires = [], head = [], out = [];
  YEARS.forEach((y, k) => {
    const h = [];
    for (let i = 0; i < n; i++) {
      let kept = 0;
      for (let j = 0; j < k; j++) kept += hires[j][i] * surv[k - j];
      h.push(Math.max(0, (demand[k][i] - supply[k][i] - kept) / surv[0]));
    }
    hires.push(h);
    const hd = [];
    for (let i = 0; i < n; i++) {
      let kept = 0;
      for (let j = 0; j <= k; j++) kept += hires[j][i] * surv[k - j];
      hd.push(supply[k][i] + kept);
    }
    head.push(hd);
    const sum = (f) => { let s = 0; for (let i = 0; i < n; i++) s += f(i); return s; };
    out.push({ year: y, supply: sum((i) => supply[k][i]), demand: sum((i) => demand[k][i]), hires: sum((i) => h[i]),
      headcount: sum((i) => hd[i]), people_cost: sum((i) => hd[i] * cells[i].cost),
      hiring_cost: sum((i) => h[i] * inp.cost_per_hire[cells[i].country]),
      contractor_cost: sum((i) => h[i] * cells[i].hire_months * lv.hire_months_x / 12 * cells[i].cost * lv.premium),
      surplus: sum((i) => Math.max(0, hd[i] - demand[k][i])),
      surplus_cost: sum((i) => Math.max(0, hd[i] - demand[k][i]) * cells[i].cost) });
  });
  return { years: out, supply, demand, hires, headcount: head, survival: surv };
}

// Totals by a cell field (department or country) for one year and one series
export function byField(inp, res, series, k, field) {
  const out = {};
  inp.cells.forEach((c, i) => { out[c[field]] = (out[c[field]] || 0) + res[series][k][i]; });
  return out;
}
