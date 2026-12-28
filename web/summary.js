// The plan in a few figures, for the page that shows the company across all the HR tools
// (https://d0m3n1c0x.github.io/staff/). app.js starts from the same settings, reads the list and measures turnover with
// the functions below, so the figures here are the ones the tool shows when it opens the same list. No page and no text.
//
//   summary(list, { cfg, budget }) -> { from, end, years, today, here, lo, hi, retire, contracts, hires, turnover, leftOut }
//   list: as shelf.open() returns it. cfg, budget: tool.json and budget/tool.json, fetched when missing. The plan is the
//   one the tool opens with: the same number of people needed every year, nobody moved.
//   turnover: { late, first, leavers, from: "file" | "example" }, "example" when the list has too few leavers to say.
import { addMonths, rates, run } from "./plan.js";
import { view } from "./shelf/shelf.js";
import { FIELDS, readPeople } from "./staff.js";

export const SHARED = ["country", "multiplier", "paid", "pln", "eurPln", "own", "flat"];
export const YEARS = 5;      // values are kept for five years even when the plan shows three
const uniq = (xs) => [...new Set(xs)].filter(Boolean).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));

export const emptyPlan = (name = "") => ({ name, demand: [], units: [], moves: [], exit_x: 1, max_hires: 0 });
export function settings(cfg, budget, day) {
  const c = cfg.client;
  return { snapshot: day, horizon: 3, split: "", country: "IT", multiplier: 1, paid: false, pln: false, eurPln: budget.rules[2026].EUR_PLN, own: {}, flat: {},
    rates: null, by: {}, retire: { on: true, shift: 0, ages: {} }, renew: c.renew, raise: c.raise, cover: c.cover, accept: c.accept, allow: ["site", "abroad", "retrain"],
    costPerHire: { ...budget.client.cost_per_hire }, months: {}, moveCost: { ...c.move_cost } };
}
// The kept list as this tool takes it, with the people who left: turnover comes from them.
export function fromList(list) {
  const v = view(list, { keys: FIELDS.map((f) => f.key), others: false, gone: true });
  if (!(v.answers.eurPln > 0)) delete v.answers.eurPln;
  return v;
}
export const read = (file, mapping, s, budget, exclude = []) => readPeople(file, mapping, { snapshot: s.snapshot, split: s.split, country: s.country, multiplier: s.multiplier, paid: s.paid, pln: s.pln, eurPln: s.eurPln,
  own: s.own, flat: s.flat, ages: s.retire.ages, rules: budget.rules, exclude: new Set(exclude) });
export const terms = (s, cfg, countries) => ({ snapshot: s.snapshot, horizon: s.horizon, pension: cfg.pension, retire: s.retire, renew: s.renew, raise: s.raise, cover: s.cover, cost_per_hire: s.costPerHire,
  months: Object.fromEntries(countries.map((c) => [c, s.months[c] ?? cfg.client.months])), move_cost: s.moveCost });
// What the file says about turnover in the last twelve months, and the rate the plan uses.
export function past(staff, how) {
  const r = rates([...staff.people, ...staff.leavers], addMonths(how.snapshot, -12), how.snapshot, how);
  return { ...r, enough: r.leavers >= 10 };
}
export function rate(s, p, cfg) {
  if (s.rates) return { ...s.rates, leavers: 0, from: "own" };
  return p.enough ? { late: p.late, first: p.first, leavers: p.leavers, from: "file" } : { late: cfg.client.turnover, first: cfg.client.turnover, leavers: 0, from: "example" };
}

export async function summary(list, { cfg, budget } = {}) {
  const get = (path) => fetch(new URL(path, import.meta.url)).then((r) => r.json());
  [cfg, budget] = await Promise.all([cfg ?? get("./tool.json"), budget ?? get("./budget/tool.json")]);
  const v = fromList(list), s = settings(cfg, budget, v.answers.snapshot);
  for (const k of SHARED) if (v.answers[k] !== undefined) s[k] = v.answers[k];
  const staff = read(v.table, v.mapping, s, budget), how = terms(s, cfg, uniq(staff.people.map((p) => p.country))), turnover = rate(s, past(staff, how), cfg);
  const { late, first, leavers } = turnover, { years } = run(staff.people, { ...how, rates: { late, first, leavers, by: s.by } }, emptyPlan()), last = years.at(-1), all = (k) => years.reduce((x, y) => x + y[k], 0);
  return { from: s.snapshot, end: last.end, years: s.horizon, today: staff.people.length, here: last.here, lo: last.here - last.range, hi: last.here + last.range,
    retire: all("retirement"), contracts: all("contract"), hires: all("hires"), turnover, leftOut: staff.bad.length };
}
