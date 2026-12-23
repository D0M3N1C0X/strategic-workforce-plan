// The people budget of one employer, person by person and month by month: the twin of src/staff_plan.py, which holds
// the explanations. tests/js/check_plan.mjs runs both on the same cases and CI fails at the first difference.
// Nothing here touches the page or the network.
export const MONTHS = 12;
export const ALL = ["dates", "raises", "hires", "turnover"];

export const monthOf = ([y, m], k) => { const i = m - 1 + k - 1; return [y + Math.floor(i / 12), (i % 12) + 1]; };

export function rulesFor(rules, year, overrides) {
  const known = Object.keys(rules).map(Number).sort((a, b) => a - b), past = known.filter((y) => y <= year);
  return { ...rules[past.length ? past[past.length - 1] : known[0]], ...overrides };
}

export function onCostItems(country, gross, base, r) {
  if (country === "IT") {
    const ivs = r.IT_CAP ? Math.min(gross, r.IT_CAP) : gross;
    return { inps: ivs * r.IT_IVS, other: gross * r.IT_OTHER, tfr: base / r.TFR_DIVISOR };
  }
  if (country === "PL") {
    return { pension: Math.min(gross, r.PL_CAP_PLN / r.EUR_PLN) * (r.PL_PENSION + r.PL_DISABILITY), accident: gross * r.PL_ACCIDENT,
      funds: gross * (r.PL_LABOUR_FUND + r.PL_FGSP), ppk: gross * r.PL_PPK * r.PPK_PARTICIPATION };
  }
  if (country === "DE") {
    const rv = Math.min(gross, r.DE_CAP_PENSION), kv = Math.min(gross, r.DE_CAP_HEALTH);
    return { pension: rv * (r.DE_PENSION + r.DE_UNEMPLOYMENT), health: kv * (r.DE_HEALTH + r.DE_HEALTH_EXTRA + r.DE_CARE),
      levies: rv * (r.DE_INSOLVENCY + r.DE_U2), accident: gross * r.DE_ACCIDENT };
  }
  if (country === "ES") {
    const b = Math.min(gross, r.ES_CAP), bands = r.ES_SOLIDARITY;
    let solidarity = 0;
    bands.forEach(([floor, rate], k) => { solidarity += Math.max(0, Math.min(gross, bands[k + 1]?.[0] ?? Infinity) - floor) * rate; });
    return { common: b * (r.ES_COMMON + r.ES_MEI), unemployment: b * (r.ES_UNEMPLOYMENT + r.ES_FOGASA + r.ES_TRAINING),
      accident: b * r.ES_ACCIDENT, solidarity };
  }
  if (!(r.FLAT?.[country] >= 0)) throw new Error(`no employer cost for ${country}`);
  return { flat: gross * r.FLAT[country] };
}
export const onCosts = (...a) => Object.values(onCostItems(...a)).reduce((s, x) => s + x, 0);

const day = (iso) => { const [y, m, d] = iso.split("-").map(Number); return Date.UTC(y, m - 1, d) / 86400000; };
export function presence(first, last, year, month) {
  const a = Date.UTC(year, month - 1, 1) / 86400000, z = Date.UTC(year, month, 0) / 86400000;
  const s = first ? Math.max(a, day(first)) : a, e = last ? Math.min(z, day(last)) : z;
  const share = Math.max(0, e - s + 1) / (z - a + 1);
  return [share, share > 0 && e === z ? 1 : 0];
}

const matches = (r, p) => ["country", "department", "level"].every((k) => !r[k] || r[k] === p[k]);
export function salary(p, m, plan, snapshot) {
  const events = plan.raises.filter((r) => r.on && matches(r, p)).map((r) => [r.month, 0, r]);
  const ch = plan.changes[p.id];
  if (ch && ch.salary !== null && ch.salary !== undefined) events.push([ch.month, 1, ch]);
  let pay = p.base;
  for (const [month, own, e] of events.sort((a, b) => a[0] - b[0] || a[1] - b[1])) {
    if (month > snapshot && month <= m) pay = own ? e.salary : e.kind === "pct" ? pay * (1 + e.value) : pay + e.value;
  }
  return pay;
}

export function turnover(rate, t, snapshot) {
  let q = 1;
  const out = [];
  for (let m = 1; m <= MONTHS; m++) {
    const left = m > snapshot ? (q * rate) / 12 : 0, frozen = t.freeze > 0 && m >= t.freeze;
    const back = m > t.lag && !frozen ? out[m - 1 - t.lag].left * t.replace : 0;
    q = q - left + back;
    out.push({ left, back, present: q });
  }
  return out;
}

// The last day someone works: the file's, or the one set on the page ("stay" keeps a person whose contract ends).
export const lastDay = (p, ch) => (!ch?.end ? p.end : ch.end === "stay" ? null : ch.end);

const STILL = { left: 0, back: 0, present: 1 };
export function run(people, plan, year, rules, use = ALL) {
  const on = Object.fromEntries(ALL.map((k) => [k, use.includes(k)])), snap = year.snapshot;
  const t = { ...plan.turnover, freeze: on.turnover ? plan.freeze : 0 };
  const cal = Array.from({ length: MONTHS }, (_, k) => monthOf(year.start, k + 1));
  const R = cal.map(([y]) => rulesFor(rules, year.price_year || y, year.overrides));
  const cells = new Map(), shares = new Map(), quiet = { raises: [], changes: {} };
  const cell = (country, department) => {
    const k = JSON.stringify([country, department]);
    if (!cells.has(k)) cells.set(k, { country, department, months: Array.from({ length: MONTHS }, () => ({ cost: 0, fte: 0, heads: 0, left: 0, hired: 0, recruiting: 0 })) });
    return cells.get(k).months;
  };
  for (const p of people) {
    if (!on.dates && !presence(p.start, p.end, ...cal[0])[0]) continue;
    const last = lastDay(p, plan.changes[p.id]);
    if (on.turnover && !shares.has(p.department)) shares.set(p.department, turnover(t.rates[p.department] ?? t.rate, t, snap));
    const q = on.turnover ? shares.get(p.department) : null;
    let was = null, wasR = null, yearly = 0;
    for (let m = 1; m <= MONTHS; m++) {
      const [share, stays] = on.dates ? presence(p.start, last, ...cal[m - 1]) : [1, 1];
      if (!share) continue;
      const pay = salary(p, m, on.raises ? plan : quiet, snap), r = R[m - 1];
      if (pay !== was || r !== wasR) {      // the yearly cost changes only with the pay or the rules
        const base = pay * p.fte, gross = base + (year.bonus_follows ? (p.bonus * pay) / p.base : p.bonus);
        yearly = gross + onCosts(p.country, gross, base, r) + p.other;
        was = pay; wasR = r;
      }
      const here = q ? q[m - 1] : STILL, c = cell(p.country, p.department)[m - 1];
      c.cost += (yearly / 12) * share * here.present;
      c.fte += p.fte * share * here.present;
      c.heads += stays * here.present;
      c.left += share * here.left;
      c.hired += share * here.back;
      c.recruiting += share * here.back * (year.cost_per_hire[p.country] ?? 0);
    }
  }
  for (const h of on.hires ? plan.hires : []) {
    if (!h.on || h.month <= snap || (t.freeze > 0 && h.month >= t.freeze)) continue;
    const base = h.base * h.fte, gross = base + h.bonus, months = cell(h.country, h.department);
    for (let m = h.month; m <= MONTHS; m++) {
      const c = months[m - 1];
      c.cost += (h.count * (gross + onCosts(h.country, gross, base, R[m - 1]))) / 12;
      c.fte += h.count * h.fte;
      c.heads += h.count;
      if (m === h.month) { c.hired += h.count; c.recruiting += h.count * (year.cost_per_hire[h.country] ?? 0); }
    }
  }
  return { cells: [...cells.values()] };
}

export const total = (result, key = "cost") => result.cells.reduce((s, c) => s + c.months.reduce((x, m) => x + m[key], 0), 0);
export const byMonth = (result, key = "cost") => Array.from({ length: MONTHS }, (_, m) => result.cells.reduce((s, c) => s + c.months[m][key], 0));

export function withActuals(result, actuals) {
  const departments = [...new Set([...result.cells.map((c) => c.department), ...Object.keys(actuals)])].sort();
  const rows = Object.fromEntries(departments.map((d) => [d, Array.from({ length: MONTHS }, (_, m) =>
    result.cells.reduce((s, c) => s + (c.department === d ? c.months[m].cost : 0), 0))]));
  const has = (d, m) => actuals[d]?.[m] !== null && actuals[d]?.[m] !== undefined;
  let closed = 0;
  while (closed < MONTHS && departments.some((d) => has(d, closed)) && departments.every((d) => has(d, closed) || !rows[d][closed])) closed++;
  for (const d of departments) for (let m = 0; m < closed; m++) rows[d][m] = actuals[d]?.[m] || 0;
  return { closed, rows };
}

export function bridge(people, plan, year, rules) {
  const before = year.start[0] - (year.start[1] === 1 ? 1 : 0);
  let prev = 0;
  return [["start", [], before], ["rules", []], ["dates", ["dates"]], ["raises", ["dates", "raises"]], ["hires", ["dates", "raises", "hires"]],
    ["turnover", ALL]].map(([name, use, price]) => {
    const x = total(run(people, plan, { ...year, price_year: price }, rules, use)), d = x - prev;
    prev = x;
    return [name, d];
  });
}
