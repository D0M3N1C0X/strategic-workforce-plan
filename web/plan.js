// The workforce plan of one employer: the twin of src/company_plan.py, which holds the explanations.
// tests/js/check_plan.mjs runs both on the same cases and CI fails at the first difference.
// Nothing here touches the page or the network.
export const Z80 = 1.2815515655446004;
export const CAUSES = ["turnover", "contract", "known", "retirement"];
const sum = (xs) => { let s = 0; for (const x of xs) s += x; return s; };

export function addMonths(iso, n) {
  const [y0, m0, d] = iso.split("-").map(Number), i = y0 * 12 + m0 - 1 + n, y = Math.floor(i / 12), m = i - y * 12 + 1;
  const last = new Date(Date.UTC(y, m, 0)).getUTCDate();
  return `${String(y).padStart(4, "0")}-${String(m).padStart(2, "0")}-${String(Math.min(d, last)).padStart(2, "0")}`;
}
const day = (iso) => { const [y, m, d] = iso.split("-").map(Number); return Date.UTC(y, m - 1, d) / 86400000; };
export const yearsBetween = (a, b) => (day(b) - day(a)) / 365.25;

// ---- pension age
export function pensionMonths(rules, country, sex, birthYear, year) {
  let best = null;
  for (const r of rules) {
    if (r.country !== country || (r.sex !== "all" && r.sex !== (sex || "M"))) continue;
    if (r.rule === "birth") { if (r.birth_from <= birthYear && birthYear <= r.birth_to) return r.months; } else if (!best || (best.from_year <= r.from_year && r.from_year <= year)) best = r;
  }
  return best ? best.months : null;
}
export function pensionDate(p, how) {
  if (!p.birth || !how.retire.on) return null;
  const shift = Math.round(how.retire.shift * 12), own = how.retire.ages[p.country], by = +p.birth.slice(0, 4), sy = +how.snapshot.slice(0, 4);
  if (own) return addMonths(p.birth, Math.round(own * 12) + shift);
  for (let y = sy; y < sy + 70; y++) {
    const m = pensionMonths(how.pension, p.country, p.sex, by, y);
    if (m === null) return null;
    if (+addMonths(p.birth, m).slice(0, 4) <= y) return addMonths(p.birth, m + shift);
  }
  return null;
}

// ---- the past
function unplanned(p, how) {
  if (p.contract_end && p.exit >= p.contract_end) return false;
  const d = pensionDate(p, how);
  return !(d && p.exit >= d);
}
export function rates(people, start, end, how) {
  const n = [0, 0], t = [0, 0];
  for (const p of people) {
    const a = p.hire && p.hire > start ? p.hire : start, b = p.exit && p.exit < end ? p.exit : end;
    if (b <= a) continue;
    const year1 = p.hire ? addMonths(p.hire, 12) : a, first = year1 > a ? Math.max(0, yearsBetween(a, b < year1 ? b : year1)) : 0;
    t[0] += first;
    t[1] += yearsBetween(a, b) - first;
    if (p.exit && start < p.exit && p.exit <= end && unplanned(p, how)) n[p.exit < year1 ? 0 : 1]++;
  }
  const leavers = n[0] + n[1], years = t[0] + t[1], all = years ? leavers / years : 0, split = n[0] >= 5 && n[1] >= 5;
  return { leavers, years, all, first: split ? n[0] / t[0] : all, late: split ? n[1] / t[1] : all, split };
}
export function backtest(people, how) {
  const snap = how.snapshot;
  let earliest = null;
  for (const p of people) if (p.exit && p.exit <= snap && (!earliest || p.exit < earliest)) earliest = p.exit;
  if (!earliest) return null;
  const w = earliest <= addMonths(snap, -23) ? 12 : 6, mid = addMonths(snap, -w), r = rates(people, addMonths(snap, -2 * w), mid, how);
  const here = people.filter((p) => (!p.hire || p.hire <= mid) && (!p.exit || p.exit > mid));
  const actual = here.filter((p) => p.exit && p.exit <= snap && unplanned(p, how)).length;
  if (r.leavers < 10 || actual < 10) return null;
  const t = yearsBetween(mid, snap);
  let left = 0, v = 0, g = 0;
  for (const p of here) {
    const h = cumulative(r.late, r.first, firstLeft(p, mid), t), s = Math.exp(-h);
    left += 1 - s; v += s * (1 - s); g += s * h;
  }
  const sd = Math.sqrt(v + (g * g) / r.leavers);
  return { months: w, from: mid, people: here.length, expected: left, low: left - Z80 * sd, high: left + Z80 * sd, actual };
}

// ---- supply
const firstLeft = (p, at) => (p.hire ? Math.max(0, yearsBetween(at, addMonths(p.hire, 12))) : 0);
const cumulative = (late, first, firstYears, t) => late * t + (first - late) * Math.min(t, firstYears);
export function deptRates(how, plan, department) {
  const r = how.rates, late = Object.hasOwn(r.by, department) ? r.by[department] : r.late, first = r.late > 0 ? (r.first * late) / r.late : r.first;
  return [late * plan.exit_x, first * plan.exit_x];
}
export const key = (u) => [u.country, u.site, u.department, u.split];
const id = (k) => JSON.stringify(k);
const order = (a, b) => { for (let i = 0; i < a.length; i++) { if (a[i] < b[i]) return -1; if (a[i] > b[i]) return 1; } return 0; };

export function units(people, extra) {
  const out = new Map(), pay = new Map(), given = new Map();
  const open = (k) => { const j = id(k); if (!out.has(j)) { out.set(j, { country: k[0], site: k[1], department: k[2], split: k[3], today: 0 }); pay.set(j, []); } return j; };
  for (const p of people) { const j = open(key(p)); out.get(j).today++; if (p.cost !== null && p.cost !== undefined) pay.get(j).push(p.cost); }
  for (const u of extra) { const j = open(key(u)); if (u.cost) given.set(j, u.cost); }
  const cells = [...out.values()].sort((a, b) => order(key(a), key(b))), keys = [...out.keys()].map((j) => JSON.parse(j)).sort(order);
  const near = [(a, b) => a[0] === b[0] && a[2] === b[2] && a[3] === b[3], (a, b) => a[0] === b[0] && a[2] === b[2], (a, b) => a[0] === b[0], (a, b) => a[2] === b[2], () => true];
  for (const u of cells) {
    const k = key(u), j = id(k), own = pay.get(j);
    let costs = own;
    for (const test of near) { if (costs.length || given.has(j)) break; costs = keys.filter((x) => test(k, x)).flatMap((x) => pay.get(id(x))); }
    u.cost = given.has(j) && !own.length ? given.get(j) : costs.length ? sum(costs) / costs.length : 0;
  }
  return cells;
}

export function supply(people, cells, how, plan) {
  const n = cells.length, H = how.horizon, at = new Map(cells.map((u, i) => [id(key(u)), i]));
  const ends = Array.from({ length: H }, (_, k) => addMonths(how.snapshot, 12 * (k + 1))), grid = () => Array.from({ length: H }, () => Array(n).fill(0));
  const here = grid(), v = grid(), grad = grid(), left = Object.fromEntries(CAUSES.map((c) => [c, grid()]));
  for (const p of people) {
    const i = at.get(id(key(p))), [late, first] = deptRates(how, plan, p.department), f = firstLeft(p, how.snapshot);
    const chance = (t) => Math.exp(-cumulative(late, first, f, t)), pension = pensionDate(p, how), known = p.exit || null;
    const stop = pension && known ? (pension < known ? pension : known) : pension || known;
    const contract = p.contract_end && !(stop && p.contract_end >= stop) ? p.contract_end : null;
    let before = 1;
    ends.forEach((end, k) => {
      const s = chance(k + 1), keep = contract && contract <= end ? how.renew : 1, now = stop && stop <= end ? 0 : s * keep, prev = k ? ends[k - 1] : "";
      let out = 0;
      if (contract && prev < contract && contract <= end) { const x = chance(Math.max(0, yearsBetween(how.snapshot, contract))) * (1 - how.renew); left.contract[k][i] += x; out += x; }
      if (stop && prev < stop && stop <= end) { const x = chance(Math.max(0, yearsBetween(how.snapshot, stop))) * keep; left[stop === known ? "known" : "retirement"][k][i] += x; out += x; }
      left.turnover[k][i] += before - now - out;
      here[k][i] += now;
      v[k][i] += now * (1 - now);
      grad[k][i] += now * cumulative(late, first, f, k + 1);
      before = now;
    });
  }
  return { here, var: v, grad, left };
}
export const spread = (v, g, leavers) => Z80 * Math.sqrt(v + (leavers ? (g * g) / leavers : 0));

// ---- demand
const FIELDS = ["site", "department", "split"];
// Which line of the plan decides each unit: the most specific one, the last among equals; -1 when none does.
export function owners(cells, rows) {
  const weight = (r) => FIELDS.filter((f) => r[f]).length;
  return cells.map((u) => rows.reduce((best, r, j) => (FIELDS.every((f) => !r[f] || r[f] === u[f]) && (best < 0 || weight(r) >= weight(rows[best])) ? j : best), -1));
}
export function demand(cells, rows, horizon) {
  const owner = owners(cells, rows), group = rows.map((_, j) => owner.flatMap((o, i) => (o === j ? [i] : [])));
  const share = (j) => { const mine = group[j].map((i) => cells[i].today), all = sum(mine); return mine.map((x) => (all ? x / all : 1 / mine.length)); };
  const out = [];
  let prev = cells.map((u) => u.today);
  for (let k = 0; k < horizon; k++) {
    const d = [...prev];
    rows.forEach((r, j) => {
      if (r.kind === "pct") for (const i of group[j]) d[i] = prev[i] * (1 + r.values[k]);
      else if (r.kind === "work") for (const i of group[j]) d[i] = (prev[i] * (1 + r.volume)) / (1 + r.output);
      else if (r.kind === "heads") { const s = share(j); group[j].forEach((i, x) => { d[i] = r.values[k] * s[x]; }); }
    });
    const rest = sum(d.filter((_, i) => owner[i] < 0 || rows[owner[i]].kind !== "ratio"));
    rows.forEach((r, j) => { if (r.kind === "ratio") { const s = share(j); group[j].forEach((i, x) => { d[i] = (rest / r.per) * s[x]; }); } });
    out.push(d);
    prev = d;
  }
  return out;
}

// ---- the plan
function moved(cells, here, moves, how, plan) {
  const at = new Map(cells.map((u, i) => [id(key(u)), i])), after = here.map((x) => [...x]), H = how.horizon;
  const done = moves.map((m) => {
    const a = at.get(id(m.from)), b = at.get(id(m.to)), k = m.year - 1;
    if (a === undefined || b === undefined || a === b || k < 0 || k >= H) return 0;
    const [late] = deptRates(how, plan, cells[b].department);
    let n = m.people;
    for (let j = k; j < H; j++) n = Math.min(n, after[j][a] / Math.exp(-late * (j - k)));
    n = Math.max(0, n);
    for (let j = k; j < H; j++) { const x = n * Math.exp(-late * (j - k)); after[j][a] -= x; after[j][b] += x; }
    return n;
  });
  return [after, done];
}
export function moveCost(a, b, how) {
  const c = how.move_cost, way = a.country !== b.country ? c.abroad : a.site !== b.site ? c.site : 0;
  return way + (a.department !== b.department || a.split !== b.split ? c.retrain : 0);
}

export function run(people, how, plan) {
  const H = how.horizon, cells = units(people, plan.units), n = cells.length, all = cells.map((_, i) => i), sup = supply(people, cells, how, plan);
  const need = demand(cells, plan.demand, H), [after, done] = moved(cells, sup.here, plan.moves, how, plan);
  const stay = cells.map((u) => { const [late, first] = deptRates(how, plan, u.department); return Array.from({ length: H }, (_, j) => Math.exp(-cumulative(late, first, 1, j + 0.5))); });
  const at = new Map(cells.map((u, i) => [id(key(u)), i])), hires = [], head = [], years = [];
  for (let k = 0; k < H; k++) {
    const kept = (i, upto) => { let s = 0; for (let j = 0; j < upto; j++) s += hires[j][i] * stay[i][k - j]; return s; };
    let h = all.map((i) => Math.max(0, (need[k][i] - after[k][i] - kept(i, k)) / stay[i][0]));
    const wanted = sum(h);
    if (plan.max_hires && wanted > plan.max_hires) h = h.map((x) => (x * plan.max_hires) / wanted);
    hires.push(h);
    const hd = all.map((i) => after[k][i] + kept(i, k + 1)), over = all.map((i) => Math.max(0, hd[i] - need[k][i])), g = (1 + how.raise) ** (k + 1);
    head.push(hd);
    const now = plan.moves.map((m, x) => [m, done[x]]).filter(([m, x]) => m.year === k + 1 && x > 0);
    years.push({ end: addMonths(how.snapshot, 12 * (k + 1)), here: sum(sup.here[k]), range: spread(sum(sup.var[k]), sum(sup.grad[k]), how.rates.leavers),
      ...Object.fromEntries(CAUSES.map((c) => [c, sum(sup.left[c][k])])),
      need: sum(need[k]), gap: sum(all.map((i) => Math.max(0, need[k][i] - sup.here[k][i]))), moves: sum(now.map(([, x]) => x)), wanted, hires: sum(h), head: sum(hd), over: sum(over),
      short: sum(all.map((i) => Math.max(0, need[k][i] - hd[i]))), payroll: sum(all.map((i) => hd[i] * cells[i].cost)) * g, over_cost: sum(all.map((i) => over[i] * cells[i].cost)) * g,
      recruiting: sum(all.map((i) => h[i] * (how.cost_per_hire[cells[i].country] ?? 0))), moving: sum(now.map(([m, x]) => x * moveCost(cells[at.get(id(m.from))], cells[at.get(id(m.to))], how))),
      cover: sum(all.map((i) => ((h[i] * (how.months[cells[i].country] ?? 0)) / 12) * cells[i].cost)) * how.cover * g });
  }
  return { units: cells, supply: sup, need, after, done, hires, head, years };
}

const KINDS = ["site", "retrain", "abroad"];
export function kind(a, b, split) {
  const same = a.department === b.department && a.split === b.split;
  if (same && a.site !== b.site) return a.country === b.country ? "site" : "abroad";
  if (a.country === b.country && a.site === b.site) {
    if (split === "role") return a.department === b.department ? "retrain" : null;
    return a.split === b.split ? "retrain" : null;
  }
  return null;
}
export function suggest(people, how, plan, allow, accept, split) {
  const cells = units(people, plan.units), n = cells.length, H = how.horizon, need = demand(cells, plan.demand, H), out = [], used = Array(n).fill(0);
  let [after, asked] = moved(cells, supply(people, cells, how, plan).here, plan.moves, how, plan);
  const at = new Map(cells.map((u, i) => [id(key(u)), i]));
  plan.moves.forEach((m, x) => { const i = at.get(id(m.from)); if (i !== undefined) used[i] += asked[x]; });      // whoever refused was already asked
  const pairs = [];
  for (let a = 0; a < n; a++) for (let b = 0; b < n; b++) { if (a === b) continue; const w = kind(cells[a], cells[b], split); if (w && allow.includes(w)) pairs.push([KINDS.indexOf(w), a, b]); }
  const late = cells.map((u) => deptRates(how, plan, u.department)[0]);
  for (let k = 0; k < H; k++) {
    const lasting = (i, sign) => { let x = Infinity; for (let j = k; j < H; j++) x = Math.min(x, (sign * (after[j][i] - need[j][i])) / Math.exp(-late[i] * (j - k))); return Math.max(0, x); };
    const over = cells.map((_, i) => Math.max(0, accept * (lasting(i, 1) + used[i]) - used[i])), under = cells.map((_, i) => lasting(i, -1));
    const size = new Map(pairs.map((p) => [p, Math.round(Math.min(over[p[1]], under[p[2]]) * 1e6)]));
    for (const [w, a, b] of [...pairs].sort((x, y) => x[0] - y[0] || size.get(y) - size.get(x) || x[1] - y[1] || x[2] - y[2])) {
      const x = Math.floor(Math.min(over[a], under[b]) + 1e-9);
      if (x < 1) continue;
      const m = { from: key(cells[a]), to: key(cells[b]), year: k + 1, people: x };
      const [next, done] = moved(cells, after, [m], how, plan);
      after = next;
      over[a] -= done[0]; under[b] -= done[0]; used[a] += done[0];
      out.push({ ...m, kind: KINDS[w] });
    }
  }
  return out;
}
