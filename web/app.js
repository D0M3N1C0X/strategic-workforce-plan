// The page: what the user loaded and decided, kept in one object, and the seven sections that show it. The arithmetic
// is in plan.js (checked against src/company_plan.py), the reading of files in staff.js. Nothing here talks to a server.
import { createI18n } from "./design/i18n.js";
import { clearMappings, download, matchColumns } from "./design/table.js";
import { workfile } from "./design/workfile.js";
import { addMonths, backtest, pensionDate, rates, run, spread } from "./plan.js";
import { FIELDS, guessSnapshot } from "./staff.js";
import { TEXT } from "./text.js";
import * as wf from "./workfile.js";
import * as data from "./ws/data.js";
import * as people from "./ws/people.js";
import * as needs from "./ws/needs.js";
import * as moves from "./ws/moves.js";
import * as plan from "./ws/plan.js";
import * as scenarios from "./ws/scenarios.js";
import * as documents from "./ws/documents.js";

const [CFG, BUDGET] = await Promise.all(["./tool.json", "./budget/tool.json"].map((u) => fetch(u).then((r) => r.json())));
const VIEWS = { data, people, needs, moves, plan, scenarios, documents };
const i18n = createI18n(TEXT, "en"), t = i18n.t, $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const copy = (x) => JSON.parse(JSON.stringify(x));
const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };

const YEARS = 5;      // values are kept for five years even when the plan shows three
const emptyPlan = (name) => ({ name, demand: [], units: [], moves: [], exit_x: 1, max_hires: 0 });
function fresh() {
  const c = CFG.client;
  return { company: "", sample: false, file: null, mapping: {}, exclude: [], scenarios: [emptyPlan(t("scBase"))], current: 0,
    settings: { snapshot: today(), horizon: 3, split: "", country: "IT", multiplier: 1, paid: false, pln: false, eurPln: BUDGET.rules[2026].EUR_PLN, own: {}, flat: {},
      rates: null, by: {}, retire: { on: true, shift: 0, ages: {} }, renew: c.renew, raise: c.raise, cover: c.cover, accept: c.accept, allow: ["site", "abroad", "retrain"],
      costPerHire: { ...BUDGET.client.cost_per_hire }, months: {}, moveCost: { ...c.move_cost } } };
}

const A = { CFG, BUDGET, YEARS, i18n, t, $, esc, copy, download, emptyPlan, today, S: null, staff: null, view: "data" };
A.S = fresh();

// ---- words and figures ------------------------------------------------------------------------------------------
A.E = (x, d = 0) => i18n.money(Math.abs(x) < 0.5 * 10 ** -d ? 0 : x, d).replace(/ /g, "\u00a0");
A.M = (x) => {
  const a = Math.abs(x), s = x < 0 ? "−" : "", it = i18n.lang === "it";
  if (a >= 999_500) { const v = i18n.number(a / 1e6, a >= 1e8 ? 1 : 2); return it ? `${s}${v}\u00a0mln\u00a0€` : `${s}€${v}M`; }
  if (a >= 1e5) { const v = i18n.number(a / 1e3, 0); return it ? `${s}${v}\u00a0mila\u00a0€` : `${s}€${v}k`; }
  return A.E(x);
};
A.n = (x, d = 0) => i18n.number(Math.abs(x) < 0.5 * 10 ** -d ? 0 : x, d).replace(/^-/, "−");
A.signed = (x, f = A.n) => (Math.abs(x) < 0.5 ? f(0) : x > 0 ? `+${f(x)}` : f(x));
A.pct = (x, d = 1) => i18n.percent(Math.abs(x) < 0.5 * 10 ** (-d - 2) ? 0 : x, d).replace(/^-/, "−");
// "1 person", "12 people": the key with "1" at its end is the singular
A.many = (k, x, more = {}) => t(Math.round(x) === 1 ? `${k}1` : k, { n: A.n(x), ...more });
A.country = (c) => (["IT", "PL", "DE", "ES"].includes(c) ? t(c) : c);
const loc = () => (i18n.lang === "it" ? "it-IT" : "en-GB");
A.date = (iso) => new Date(`${iso}T00:00:00Z`).toLocaleDateString(loc(), { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
A.end = (k, style = "short") => new Date(`${addMonths(A.S.settings.snapshot, 12 * k)}T00:00:00Z`).toLocaleDateString(loc(), { month: style, year: "numeric", timeZone: "UTC" });
A.years = () => Array.from({ length: A.S.settings.horizon }, (_, k) => k + 1);
A.fail = (text) => { const m = $("error"); m.textContent = text || ""; m.className = `s-msg is-error${text ? " is-shown" : ""}`; if (text) m.scrollIntoView({ block: "center" }); };

// Bring a part of the page to the top, gently unless the person asked the system for less motion.
A.show = (id) => $(id).scrollIntoView({ block: "start", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth" });

// ---- the plan ------------------------------------------------------------------------------------------------------
A.plan = () => A.S.scenarios[A.S.current];
let memo = new Map(), past = null;
const base = () => {
  const s = A.S.settings;
  return { snapshot: s.snapshot, horizon: s.horizon, pension: CFG.pension, retire: s.retire, renew: s.renew, raise: s.raise, cover: s.cover, cost_per_hire: s.costPerHire,
    months: Object.fromEntries(A.countries().map((c) => [c, s.months[c] ?? CFG.client.months])), move_cost: s.moveCost };
};
// What the file says about turnover: the last twelve months, and the same rule tried on an earlier stretch.
A.past = () => {
  if (past) return past;
  const s = A.S.settings, all = [...A.staff.people, ...A.staff.leavers], how = base();
  const r = rates(all, addMonths(s.snapshot, -12), s.snapshot, how);
  past = { ...r, enough: r.leavers >= 10, test: backtest(all, how) };
  return past;
};
A.rates = () => {
  const s = A.S.settings, p = A.past();
  if (s.rates) return { ...s.rates, leavers: 0, from: "own" };
  return p.enough ? { late: p.late, first: p.first, leavers: p.leavers, from: "file" } : { late: CFG.client.turnover, first: CFG.client.turnover, leavers: 0, from: "example" };
};
A.how = () => { const { late, first, leavers } = A.rates(); return { ...base(), rates: { late, first, leavers, by: A.S.settings.by } }; };
A.planOf = (sc) => ({ units: sc.units, moves: sc.moves, exit_x: sc.exit_x, max_hires: sc.max_hires, demand: sc.demand });
A.runWith = (sc) => run(A.staff.people, A.how(), A.planOf(sc));
// Everything the sections show about one scenario, computed once until something changes.
A.calc = (sc = A.plan()) => {
  if (memo.has(sc)) return memo.get(sc);
  const r = A.runWith(sc), Y = r.years, all = (f) => Y.reduce((s, y) => s + y[f], 0), last = Y.at(-1);
  const x = { ...r, last, today: A.staff.people.length, hired: all("hires"), movedAll: all("moves"), recruiting: all("recruiting"), moving: all("moving"), cover: all("cover"), overCost: all("over_cost"),
    once: all("recruiting") + all("moving") + all("cover"), left: Object.fromEntries(["turnover", "contract", "known", "retirement"].map((c) => [c, all(c)])) };
  memo.set(sc, x);
  return x;
};
A.hasPay = () => A.staff.people.some((p) => p.cost !== null);
A.pensions = () => { const how = base(), end = addMonths(how.snapshot, 12 * how.horizon); return A.staff.people.filter((p) => { const d = pensionDate(p, how); return d && d <= end; }); };
const uniq = (xs) => [...new Set(xs)].filter(Boolean).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
const list = (f) => uniq([...(A.staff?.people ?? []), ...A.plan().units].map((p) => p[f]));
A.countries = () => list("country");
A.sites = () => list("site");
A.departments = () => list("department");
A.splits = () => list("split");
// A unit in words; the site is left out when there is only one.
A.unit = (u) => [A.sites().length > 1 ? u.site : "", u.department, u.split].filter(Boolean).join(" · ");
A.unitOf = ([country, site, department, split]) => ({ country, site, department, split });
// Sums over units sharing a field, for any list of one number per unit
A.sumBy = (x, f, values) => { const out = new Map(); x.units.forEach((u, i) => { const k = f === "unit" ? A.unit(u) : u[f]; out.set(k, (out.get(k) ?? 0) + values[i]); }); return new Map([...out].sort((a, b) => a[0].localeCompare(b[0], undefined, { numeric: true }))); };
A.rangeOf = (x, k, pick) => { let v = 0, g = 0; x.units.forEach((u, i) => { if (!pick || pick(u)) { v += x.supply.var[k][i]; g += x.supply.grad[k][i]; } }); return spread(v, g, A.how().rates.leavers); };

// ---- what the page shows ------------------------------------------------------------------------------------------
let dirty = false, fileName = "";
A.ready = () => Boolean(A.staff?.people.length && !A.staff.issues.some((i) => i.level === "stop"));
A.changed = (settings = false) => { memo = new Map(); past = null; dirty = true; if (settings) data.reread(A); chrome(); };
A.render = () => { VIEWS[A.view].render(A); chrome(); };
function chrome() {
  const ok = A.ready();
  document.querySelectorAll("#line button").forEach((b) => {
    b.disabled = b.dataset.v !== "data" && !ok;
    if (b.dataset.v === A.view) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current");
  });
  document.querySelectorAll("[data-view]").forEach((v) => { v.hidden = v.dataset.view !== A.view; });
  $("use").hidden = !ok || !["needs", "moves", "plan", "documents"].includes(A.view);
  if (!$("use").hidden) {
    $("use-scenario").innerHTML = A.S.scenarios.map((s, k) => `<option value="${k}" ${k === A.S.current ? "selected" : ""}>${esc(s.name)}</option>`).join("");
    const x = A.calc();
    $("use-total").textContent = t("useTotal", { d: A.end(A.S.settings.horizon), n: A.n(x.last.need), h: A.n(x.hired), m: A.n(x.movedAll) });
  }
  $("save").disabled = $("clear").disabled = !A.S.file;
  $("save-state").textContent = !A.S.file || A.S.sample ? "" : dirty ? t("unsaved") : fileName ? t("saved") : "";
  document.title = A.S.company ? `${A.S.company} · ${t("docTitle")}` : t("docTitle");
}
A.go = (view, push = true) => {
  if (!VIEWS[view] || (view !== "data" && !A.ready())) view = "data";
  A.view = view;
  A.render();
  if (push) { history.pushState({ view }, "", `#${view}`); scrollTo({ top: 0 }); }
  document.querySelector(`#line [data-v="${view}"]`).scrollIntoView({ block: "nearest", inline: "center" });
};
// Draw again after a change, leaving the keyboard where it was.
A.redraw = (settings = false) => { const at = document.activeElement?.id; A.changed(settings); A.render(); if (at) $(at)?.focus({ preventScroll: true }); };
document.querySelectorAll("#line button").forEach((b) => b.addEventListener("click", () => A.go(b.dataset.v)));
addEventListener("popstate", () => A.go(location.hash.slice(1) || "data", false));
$("use-scenario").addEventListener("change", (e) => { A.S.current = +e.target.value; A.changed(); A.render(); });
$("company").addEventListener("input", (e) => { A.S.company = e.target.value.trim(); dirty = true; chrome(); });

// a small label beside the pointer, for the charts
const tip = $("tip");
document.addEventListener("pointermove", (e) => {
  const at = e.target.closest?.("[data-tip]");
  tip.hidden = !at;
  if (!at) return;
  tip.textContent = at.dataset.tip;
  const r = tip.getBoundingClientRect();
  tip.style.left = `${Math.min(innerWidth - r.width - 8, e.clientX + 14)}px`;
  tip.style.top = `${e.clientY + 20 + r.height > innerHeight ? e.clientY - r.height - 12 : e.clientY + 20}px`;
});

// ---- the working file ---------------------------------------------------------------------------------------------
const dialog = $("dialog");
let onPassword = null;
function ask(title, text, twice, action) {
  $("dialog-title").textContent = $("dialog-ok").textContent = title;
  $("dialog-text").textContent = text;
  $("twice").hidden = $("password-help").hidden = !twice;
  $("password").value = $("password-2").value = "";
  $("password").autocomplete = twice ? "new-password" : "current-password";
  $("dialog-error").className = "s-msg is-error";
  onPassword = action;
  dialog.showModal();
}
A.ask = ask;
$("dialog-cancel").addEventListener("click", () => dialog.close());
$("dialog-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  $("dialog-ok").disabled = true;
  try { await onPassword($("password").value); dialog.close(); } catch (err) {
    $("dialog-error").textContent = { short: t("eShort"), different: t("eDifferent"), format: t("e_format"), version: t("e_version"), password: t("e_password") }[err.message] || err.message;
    $("dialog-error").className = "s-msg is-error is-shown";
  } finally { $("dialog-ok").disabled = false; }
});
$("save").addEventListener("click", () => ask(t("lSaveT"), t("lSaveP"), true, async (pw) => {
  if (pw.length < wf.MIN_PASSWORD) throw new Error("short");
  if (pw !== $("password-2").value) throw new Error("different");
  fileName = `${i18n.lang === "it" ? "piano_personale" : "workforce_plan"}_${A.S.settings.snapshot}.plan`;
  download(await wf.lock({ state: A.S }, pw), fileName, "application/json");
  dirty = false;
  chrome();
}));
$("open").addEventListener("click", () => $("file-work").click());
$("file-work").addEventListener("change", async (e) => {
  const f = e.target.files[0];
  e.target.value = "";
  if (!f) return;
  const text = await f.text();
  let budget = false;
  try { budget = JSON.parse(text)?.format === "people-budget"; } catch { /* the password dialog will say it */ }
  ask(t("lOpenT"), t(budget ? "lOpenBudget" : "lOpenP"), false, async (pw) => {
    const { state } = await (budget ? workfile("people-budget") : wf).unlock(text, pw), first = fresh();
    if (budget) { adopt(state, first); fileName = ""; } else {
      A.S = { ...first, ...state, settings: { ...first.settings, ...state.settings } };
      fileName = f.name;
    }
    A.fail("");
    A.changed(true);
    dirty = budget;
    $("company").value = A.S.company;
    A.go(A.ready() && !budget ? "plan" : "data");
  });
});
// The People budget's working file holds the same staff list: take it with its columns, pay and rates.
function adopt(b, first) {
  // a budget knows no sites or leavers, so its other columns are matched here; the kept list comes with every column named
  const own = b.day ? {} : matchColumns(b.file.headers, FIELDS).mapping, s = first.settings, from = b.settings ?? {};
  for (const [k, h] of Object.entries(b.mapping ?? {})) if (h && FIELDS.some((f) => f.key === k) && !(k === "contract_end" && h === own.exit_date)) own[k] = h;
  A.S = { ...first, company: b.company ?? "", file: b.file, mapping: own, exclude: b.exclude ?? [], sample: Boolean(b.sample) };
  for (const k of ["country", "multiplier", "paid", "pln", "eurPln", "own", "flat"]) if (from[k] !== undefined) s[k] = from[k];
  Object.assign(s.costPerHire, from.costPerHire);
  s.snapshot = b.day ?? guessSnapshot(b.file, own, today());
  data.reread(A);
  data.seed(A);
}
// The staff list kept on this device for all the HR tools.
A.adoptList = (list) => {
  adopt({ company: A.S.company, ...list }, fresh());
  past = null; fileName = "";
  A.fail("");
  A.changed(true);
  $("company").value = A.S.company;
  A.render();
};
A.reset = () => { A.S = { ...fresh(), company: A.S.company }; A.staff = null; past = null; fileName = ""; memo = new Map(); };
$("clear").addEventListener("click", () => {
  if (!confirm(t("clearAsk"))) return;
  A.S.company = $("company").value = "";
  A.reset(); clearMappings(); A.fail(""); dirty = false;
  A.go("data");
});
addEventListener("beforeunload", (e) => { if (dirty && A.S.file && !A.S.sample) e.preventDefault(); });

// ---- start --------------------------------------------------------------------------------------------------------
i18n.apply();
i18n.onChange(() => A.render());
matchMedia("(max-width: 599px)").addEventListener("change", () => A.render());
data.start(A);
document.querySelectorAll("[data-wait]").forEach((b) => { b.disabled = false; });
A.render();
if (location.protocol === "https:" && "serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
