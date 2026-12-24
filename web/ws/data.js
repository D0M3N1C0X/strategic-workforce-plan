// Section 1: the staff file, its columns, the day and length of the plan, the costs and the check.
import { readTable, matchColumns, savedMapping, rememberMapping, parseCsv } from "../design/table.js";
import { FIELDS, guessSnapshot, readPeople } from "../staff.js";
import { view } from "../shelf/shelf.js";
import { shelfStrip } from "../shelf/strip.js";

let editColumns = false, openCosts = false, strip;

export function reread(A) {
  const { S } = A;
  if (!S.file || FIELDS.some((f) => f.required && !S.mapping[f.key])) { A.staff = null; return; }
  const s = S.settings, B = A.BUDGET.rules;
  A.staff = readPeople(S.file, S.mapping, { snapshot: s.snapshot, split: s.split, country: s.country, multiplier: s.multiplier, paid: s.paid, pln: s.pln, eurPln: s.eurPln, own: s.own, flat: s.flat, ages: s.retire.ages, rules: B, exclude: new Set(S.exclude) });
}

// A line for each department, at today's staff: the starting point of a plan.
export function seed(A) {
  for (const sc of A.S.scenarios) if (!sc.demand.length && A.staff) {
    const names = [...new Set(A.staff.people.map((p) => p.department))].sort((a, b) => a.localeCompare(b));
    sc.demand = names.map((department) => ({ site: "", department, split: "", kind: "pct", values: Array(A.YEARS).fill(0) }));
  }
}

function take(A, table, name) {
  if (!table.rows.length) throw new Error(A.t("k_empty"));
  A.reset();
  A.S.file = { name, headers: table.headers, rows: table.rows, lines: table.lines, decimalComma: table.decimalComma };
  A.S.mapping = matchColumns(table.headers, FIELDS, savedMapping("plan", table.headers)).mapping;
  A.S.settings.snapshot = guessSnapshot(A.S.file, A.S.mapping, A.today());
  editColumns = false;
}

export function start(A) {
  const { $, t } = A, input = $("file-staff"), drop = $("drop-staff");
  const load = async (f) => {
    try { take(A, await readTable(f, { fields: FIELDS }), f.name); A.fail(""); A.changed(true); seed(A); A.render(); $("data-steps").scrollIntoView({ block: "start", behavior: "smooth" }); } catch (e) { A.fail(t("eFile", { f: f.name, e: e.message })); }
    input.value = "";
  };
  input.addEventListener("change", () => input.files[0] && load(input.files[0]));
  drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("is-over"); });
  drop.addEventListener("dragleave", () => drop.classList.remove("is-over"));
  drop.addEventListener("drop", (e) => { e.preventDefault(); drop.classList.remove("is-over"); if (!input.disabled && e.dataTransfer.files[0]) load(e.dataTransfer.files[0]); });
  $("sample").addEventListener("click", async () => {
    const table = parseCsv(await fetch("./sample_staff.csv").then((r) => r.text()), FIELDS), ex = A.CFG.sample;
    take(A, table, "sample_staff.csv");
    // five years of values, the last one carried on
    const five = (rows) => rows.map((r) => (r.values ? { ...r, values: Array.from({ length: A.YEARS }, (_, k) => r.values[Math.min(k, r.values.length - 1)]) } : { ...r }));
    const hub = { ...A.emptyPlan(t("scHub")), demand: five(ex.hub), moves: A.copy(ex.moves) };
    Object.assign(A.S, { sample: true, scenarios: [{ ...A.emptyPlan(t("scBase")), demand: five(ex.demand) }, hub], current: 1 });
    Object.assign(A.S.settings, { snapshot: ex.snapshot, months: { ...ex.months } });
    A.fail("");
    A.changed(true);
    A.go("plan");
  });
  shelf(A);
}

// The staff list kept on this device for all the HR tools. Here it comes whole, with the people who left: turnover and
// the test on the past are read from them.
const SHARED = ["snapshot", "multiplier", "paid", "country", "pln", "eurPln", "own", "flat"];
function shelf(A) {
  strip = shelfStrip({ at: A.$("shelf"), i18n: A.i18n,
    current: () => A.S.file && { table: A.S.file, name: A.S.file.name, company: A.S.company, mapping: A.S.mapping, sample: A.S.sample, answers: Object.fromEntries(SHARED.map((k) => [k, A.S.settings[k]])) },
    use: (list) => {
      const v = view(list, { keys: FIELDS.map((f) => f.key), others: false, gone: true });
      if (!(v.answers.eurPln > 0)) delete v.answers.eurPln;
      editColumns = false;
      A.adoptList({ ...(v.company && { company: v.company }), day: v.answers.snapshot, file: { name: v.name, ...v.table }, mapping: v.mapping, settings: v.answers });
      A.$("data-steps").scrollIntoView({ block: "start", behavior: "smooth" });
    } });
}

const options = (list, value) => list.map(([v, label]) => `<option value="${v}" ${String(v) === String(value) ? "selected" : ""}>${label}</option>`).join("");
export const field = (A, id, label, control, sub = "") => `<div class="s-field"><label for="${id}">${A.esc(label)}</label>${control}${sub ? `<small>${A.esc(sub)}</small>` : ""}</div>`;
export const unit = (input, u) => `<span class="unit">${input}<span>${u}</span></span>`;
const shown = (x) => Math.round(x * 10000) / 100;

export function render(A) {
  const { S, t, esc, $ } = A, s = S.settings, F = (...a) => field(A, ...a);
  $("staff-name").textContent = S.file ? `${S.file.name} · ${A.n(S.file.rows.length)}` : "";
  $("drop-staff").classList.toggle("is-done", Boolean(S.file));
  $("sample-note").hidden = !S.sample;
  strip.refresh();
  if (!S.file) { $("data-steps").innerHTML = ""; return; }
  const missing = FIELDS.filter((f) => f.required && !S.mapping[f.key]), edit = editColumns || missing.length;
  const absent = ["site", "hire_date", "exit_date", "birth_date", "base_salary"].filter((k) => !S.mapping[k] && !(k === "birth_date" && S.mapping.age));
  const columns = `<div class="s-card"><h2><span class="s-step">2</span>${esc(t("s2"))}</h2><p class="s-sub">${esc(missing.length ? t("colMissing") : t("colSub"))}</p>
    ${edit ? `<div class="s-map">${FIELDS.map((f) => `<div class="s-map-row${f.required && !S.mapping[f.key] ? " is-missing" : ""}"><label class="need" for="m-${f.key}">${esc(t(`f_${f.key}`))}<small>${esc(t(f.required ? "required" : `why_${f.key}`))}</small></label>
      <select class="s-select" id="m-${f.key}" data-map="${f.key}"><option value="">${esc(t("notInFile"))}</option>${S.file.headers.filter(Boolean).map((h) => `<option ${h === S.mapping[f.key] ? "selected" : ""}>${esc(h)}</option>`).join("")}</select></div>`).join("")}</div>`
      : `<span class="s-pill is-ok">${esc(t("colOk", { n: FIELDS.filter((f) => S.mapping[f.key]).length }))}</span> <button type="button" class="s-btn is-small" id="edit-columns">${esc(t("change"))}</button>`}
    ${absent.length && !missing.length ? `<ul class="law">${absent.map((k) => `<li><b>${esc(t("without", { f: t(`f_${k}`) }))}</b>${esc(t(`without_${k}`))}</li>`).join("")}</ul>` : ""}</div>`;
  if (missing.length) { $("data-steps").innerHTML = columns; wire(A); return; }

  const flat = A.staff.issues.filter((i) => i.code === "flatMissing").map((i) => i.detail), listed = [...new Set([...A.countries(), ...flat])].sort();
  const others = listed.filter((c) => !["IT", "PL", "DE", "ES"].includes(c)), pay = Boolean(S.mapping.base_salary);
  const year = `<div class="s-card"><h2><span class="s-step">3</span>${esc(t("s3"))}</h2><div class="s-fields">
    ${F("y-snapshot", t("ySnapshot"), `<input type="date" id="y-snapshot" max="${A.today()}" value="${s.snapshot}">`, t("ySnapshotSub"))}
    ${F("y-horizon", t("yHorizon"), `<select id="y-horizon">${options([3, 4, 5].map((k) => [k, esc(t("nYears", { n: k }))]), s.horizon)}</select>`)}
    ${S.mapping.level || S.mapping.role ? F("y-split", t("ySplit"), `<select id="y-split">${options([["", esc(t("spNone"))], ...["level", "role"].filter((k) => S.mapping[k]).map((k) => [k, esc(t(`sp_${k}`))])], s.split)}</select>`, t("ySplitSub")) : ""}
    ${S.mapping.country ? "" : F("y-country", t("yCountry"), `<select id="y-country">${options(["IT", "PL", "DE", "ES"].map((c) => [c, esc(t(c))]), s.country)}</select>`, t("yCountrySub"))}
    ${pay ? F("y-period", t("yPeriod"), `<select id="y-period">${options([[1, esc(t("p1"))], [12, esc(t("p12"))], [13, esc(t("p13"))], [14, esc(t("p14"))]], s.multiplier)}</select>`) : ""}
    ${pay && S.mapping.fte ? F("y-basis", t("yBasis"), `<select id="y-basis">${options([[0, esc(t("bFull"))], [1, esc(t("bPaid"))]], +s.paid)}</select>`) : ""}
    ${pay && listed.includes("PL") ? F("y-pln", t("yPln"), `<select id="y-pln">${options([[0, "EUR €"], [1, "PLN zł"]], +s.pln)}</select>`) + F("y-fx", t("yFx"), `<input type="number" id="y-fx" min="1" max="10" step="0.0001" value="${s.eurPln}">`) : ""}
    </div></div>`;

  const num = (id, attr, value, u, step = "100") => unit(`<input type="number" id="${id}" ${attr} min="0" step="${step}" value="${value ?? ""}">`, u);
  const costs = `<div class="s-card"><h2><span class="s-step">4</span>${esc(t("s4"))}</h2><p class="s-sub">${esc(t("s4sub"))}</p>
    ${pay && others.length ? `<div class="s-fields">${others.map((c, i) => F(`flat-${i}`, t("rFlat", { c }), num(`flat-${i}`, `data-flat="${esc(c)}" max="200"`, s.flat[c] >= 0 ? shown(s.flat[c]) : "", "%", "0.1"), t("rFlatSub"))).join("")}</div>` : ""}
    <details class="more" id="costs" ${openCosts ? "open" : ""}><summary>${esc(t("costsMore"))}</summary>
    ${listed.map((c, i) => `<h3>${esc(A.country(c))}</h3><div class="s-fields">${F(`hire-${i}`, t("rHire"), num(`hire-${i}`, `data-hire="${esc(c)}"`, s.costPerHire[c] ?? 0, "€"))}${F(`mon-${i}`, t("rMonths"), num(`mon-${i}`, `data-months="${esc(c)}" max="24"`, s.months[c] ?? A.CFG.client.months, esc(t("months")), "0.1"))}</div>`).join("")}
    <h3>${esc(t("moveCosts"))}</h3><div class="s-fields">${["site", "abroad", "retrain"].map((k) => F(`mc-${k}`, t(`mc_${k}`), num(`mc-${k}`, `data-mc="${k}"`, s.moveCost[k], "€"))).join("")}</div>
    <h3>${esc(t("overTime"))}</h3><div class="s-fields">${F("y-raise", t("yRaise"), num("y-raise", 'max="20"', shown(s.raise), "%", "0.1"), t("yRaiseSub"))}${F("y-cover", t("yCover"), num("y-cover", 'max="400"', shown(s.cover), "%", "5"), t("yCoverSub"))}</div>
    <p class="note">${esc(t("costsNote"))}</p></details></div>`;

  const { issues, bad, people, leavers } = A.staff, stop = issues.some((i) => i.level === "stop");
  const line = (r) => (r.length ? `<br><small>${esc(t("kRows", { r: r.slice(0, 8).join(", ") }))}${r.length > 8 ? ` ${esc(t("kMore", { n: A.n(r.length - 8) }))}` : ""}</small>` : "");
  const said = [bad.length ? t("kStop", { n: A.n(bad.length) }) : stop ? t("kStopFile") : t("kRead", { n: A.n(people.length), l: A.n(leavers.length) }), !stop && issues.length ? t("kLook") : "", S.exclude.length ? t("kExcluded", { n: A.n(S.exclude.length) }) : ""].filter(Boolean).join(" ");
  const check = `<div class="s-card" id="check"><h2><span class="s-step">5</span>${esc(t("s5"))}</h2><p class="s-sub" role="status">${esc(said)}</p>
    <ul class="checks">${issues.map((i) => `<li><span class="s-pill is-${i.level === "stop" ? "high" : "medium"}">${esc(t(i.level))}</span><p>${esc(t(`k_${i.code}`, { d: i.code.startsWith("leavers") ? A.date(i.detail) : i.detail ?? "", s: A.date(s.snapshot) }))}${line(i.rows)}</p></li>`).join("")}</ul>
    <div class="s-actions">${bad.length ? `<button type="button" class="s-btn is-small" id="exclude">${esc(t("exclude"))}</button>` : ""}${S.exclude.length ? `<button type="button" class="s-btn is-small" id="include">${esc(t("include"))}</button>` : ""}</div></div>
    <div class="run"><button type="button" class="s-btn is-primary" id="go" ${A.ready() ? "" : "disabled"}>${esc(t("go"))}</button></div>`;
  $("data-steps").innerHTML = columns + year + costs + check;
  wire(A);
}

function wire(A) {
  const { S, $ } = A, s = S.settings, redraw = () => { A.redraw(true); };
  const on = (id, fn) => $(id)?.addEventListener("change", (e) => { fn(e.target); redraw(); });
  const each = (sel, fn) => document.querySelectorAll(sel).forEach((x) => x.addEventListener("change", () => { fn(x); redraw(); }));
  // sites, departments and levels are the plan's own words: when they change, the lines written on the old ones go
  const restart = () => { S.scenarios = [A.emptyPlan(S.scenarios[0].name)]; S.current = 0; reread(A); seed(A); };
  $("edit-columns")?.addEventListener("click", () => { editColumns = true; A.render(); });
  each("[data-map]", (x) => {
    editColumns = true;
    S.mapping = { ...S.mapping, [x.dataset.map]: x.value };
    S.exclude = [];
    rememberMapping("plan", S.file.headers, S.mapping);
    if (["hire_date", "exit_date"].includes(x.dataset.map)) s.snapshot = guessSnapshot(S.file, S.mapping, A.today());
    if (["site", "country", "department", s.split].includes(x.dataset.map)) restart();
  });
  on("y-snapshot", (e) => { if (/^\d{4}-\d\d-\d\d$/.test(e.value) && e.value >= "2015-01-01" && e.value <= A.today()) s.snapshot = e.value; });
  on("y-horizon", (e) => { s.horizon = +e.value; });
  on("y-split", (e) => {
    s.split = e.value;
    // lines about whole departments still hold; moves and lines on single levels or roles do not
    for (const sc of S.scenarios) { sc.moves = []; sc.units = []; sc.demand = sc.demand.filter((r) => !r.split); }
  });
  on("y-country", (e) => { s.country = e.value; restart(); });
  on("y-period", (e) => { s.multiplier = +e.value; });
  on("y-basis", (e) => { s.paid = e.value === "1"; });
  on("y-pln", (e) => { s.pln = e.value === "1"; });
  on("y-fx", (e) => { if (+e.value > 0) s.eurPln = +e.value; });
  on("y-raise", (e) => { if (+e.value >= 0 && +e.value <= 20) s.raise = +e.value / 100; });
  on("y-cover", (e) => { if (+e.value >= 0) s.cover = +e.value / 100; });
  each("[data-flat]", (x) => { if (x.value !== "" && +x.value >= 0) s.flat[x.dataset.flat] = +x.value / 100; else delete s.flat[x.dataset.flat]; });
  each("[data-hire]", (x) => { if (+x.value >= 0) s.costPerHire[x.dataset.hire] = +x.value; });
  each("[data-months]", (x) => { if (+x.value >= 0) s.months[x.dataset.months] = +x.value; });
  each("[data-mc]", (x) => { if (+x.value >= 0) s.moveCost[x.dataset.mc] = +x.value; });
  $("costs")?.addEventListener("toggle", (e) => { openCosts = e.target.open; });
  $("exclude")?.addEventListener("click", () => { S.exclude = [...S.exclude, ...A.staff.bad]; A.redraw(true); seed(A); A.redraw(); });
  $("include")?.addEventListener("click", () => { S.exclude = []; redraw(); });
  $("go")?.addEventListener("click", () => A.go("people"));
}
