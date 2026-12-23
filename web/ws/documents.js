// Section 7: the note for the board, the workbook, the hires for recruiting, the first year for the People budget.
import { writeXlsx } from "../design/xlsx.js";
import { writeDocx, toHtml } from "../docx.js";
import { addMonths } from "../plan.js";
import * as budgetFile from "../budget/workfile.js";
import { lineHow, lineName } from "./needs.js";
import { effectSays, laws } from "./moves.js";
import { rateSays, testSays } from "./people.js";
import { byGroup, MONEY_ROWS, PAY_ROWS, sentence, YEAR_ROWS } from "./plan.js";

let open = false;
const r2 = (x) => Math.round(x * 100) / 100, r1 = (x) => Math.round(x * 10) / 10, lower = (s) => s[0].toLowerCase() + s.slice(1);

function assumptions(A) {
  const { t, S } = A, s = S.settings, sc = A.plan(), out = [t("aStaff", { f: S.file.name, n: A.n(A.staff.people.length), d: A.date(s.snapshot) })];
  if (S.exclude.length) out.push(t("aExcluded", { n: A.n(S.exclude.length) }));
  out.push(rateSays(A), testSays(A));
  if (s.rates) { const r = A.rates(); out.push(t("aRates", { l: A.pct(r.late), f: A.pct(r.first) })); }
  const by = Object.entries(s.by);
  if (by.length) out.push(t("aBy", { l: by.map(([d, v]) => `${d} ${A.pct(v)}`).join(", ") }));
  if (sc.exit_x !== 1) out.push(t("aExit", { p: t(sc.exit_x < 1 ? "lessBy" : "moreBy", { p: A.pct(Math.abs(sc.exit_x - 1), 0) }) }));
  if (S.mapping.contract_end) out.push(t("aRenew", { p: A.pct(s.renew, 0) }));
  if (A.staff.people.some((p) => p.birth)) out.push(s.retire.on ? t("aRetire", { x: lower(s.retire.shift ? t(s.retire.shift < 0 ? "reBefore" : "reAfter", { n: Math.abs(s.retire.shift) }) : t("reAt")) }) : t("aNoRetire"));
  if (sc.max_hires) out.push(t("aMax", { n: A.n(sc.max_hires) }));
  out.push(t("aCosts", { l: A.countries().map((c) => `${A.country(c)} ${A.E(s.costPerHire[c] ?? 0)}`).join(", "), a: A.E(s.moveCost.site), b: A.E(s.moveCost.abroad), c: A.E(s.moveCost.retrain) }));
  if (A.hasPay() && s.raise) out.push(t("aPay", { r: A.pct(s.raise) }));
  return out.filter(Boolean);
}

export function note(A) {
  const { t, S } = A, x = A.calc(), sc = A.plan(), H = S.settings.horizon, years = A.years(), out = [];
  const net = (v) => (Math.abs(v) < 0.5 ? "0" : A.signed(v));
  out.push({ h1: `${t("nTitle", { a: A.end(0), b: A.end(H) })}${S.company ? `: ${S.company}` : ""}` }, { small: t("nDraft", { d: A.date(A.today()), s: sc.name }) });
  out.push({ h2: t("nAnswer") }, { p: sentence(A, x) });
  out.push({ h2: t("nYearly") }, { table: [["", ...years.map((k) => A.end(k))], ...YEAR_ROWS.filter(([f, main]) => main || x.years.some((y) => y[f] >= 0.5)).map(([f, main]) => [t(`y_${f}`), ...x.years.map((y) => A.n(y[f]))].map((c) => (main ? `**${c}**` : c)))] });
  out.push({ h2: t("nWhere") }, { table: [[t("department"), t("today"), t("hHere"), t("hNet"), t("hHires"), t("hNeed")], ...byGroup(A, x, "department").map((r) => [r.name, A.n(r.today), A.n(r.here), net(r.net), A.n(r.hires), A.n(r.need)])] });
  if (A.sites().length > 1) out.push({ table: [[t("site"), t("today"), t("hHere"), t("hNet"), t("hHires"), t("hNeed")], ...byGroup(A, x, "site").map((r) => [r.name, A.n(r.today), A.n(r.here), net(r.net), A.n(r.hires), A.n(r.need)])] });
  out.push({ h2: t("nNeeds") }, ...(sc.demand.length ? sc.demand.map((r) => ({ li: `**${lineName(A, r)}**: ${lineHow(A, r)}` })) : [{ p: t("nNoLines") }]));
  const moves = sc.moves.map((m, i) => [m, x.done[i]]).filter(([, n]) => n >= 0.05);
  if (moves.length) {
    out.push({ h2: t("nMoves") }, { p: effectSays(A) }, { table: [[t("from"), t("to"), t("by"), t("people")], ...moves.map(([m, n]) => [A.unit(A.unitOf(m.from)), A.unit(A.unitOf(m.to)), A.end(m.year), A.n(n, n % 1 > 0.05 && n < 10 ? 1 : 0)])] });
    for (const [c, text] of laws(A, sc.moves)) out.push({ li: `**${c}**: ${text}` });
  }
  const money = [...MONEY_ROWS.filter((f) => x.years.some((y) => y[f] >= 0.5)), ...(A.hasPay() ? PAY_ROWS : [])];
  if (money.length) out.push({ h2: t("tbCosts") }, { table: [["", ...years.map((k) => A.end(k))], ...money.map((f) => [t(`y_${f}`), ...x.years.map((y) => A.E(y[f]))])] });
  if (S.scenarios.length > 1) out.push({ h2: t("nScen") }, { table: [[t("scenario"), t("kpHires"), t("kpMoves"), t("y_over"), t("kpOnce")], ...S.scenarios.map((k) => { const y = A.calc(k); return [k.name, A.n(y.hired), A.n(y.movedAll), A.n(y.last.over), A.E(y.once)]; })] });
  out.push({ h2: t("nAssume") }, ...assumptions(A).map((li) => ({ li })));
  out.push({ h2: t("nLimits") }, ...["nLimit1", "nLimit2", "nLimit3", "nLimit4"].map((k) => ({ li: t(k) })));
  return out;
}

export function workbook(A) {
  const { t, S } = A, x = A.calc(), sc = A.plan(), years = A.years(), pay = A.hasPay(), L = Boolean(S.settings.split);
  const unit = (u) => [A.country(u.country), u.site, u.department, ...(L ? [u.split] : [])], head = [t("country"), t("site"), t("department"), ...(L ? [t(`sp1_${S.settings.split}`)] : [])], wide = head.map(() => 20);
  const sheets = [
    { name: t("x_years"), widths: [46, ...years.map(() => 16)], rows: [[t("nTitle", { a: A.end(0), b: A.end(S.settings.horizon) }), ...years.map((k) => A.end(k))], ...YEAR_ROWS.map(([f]) => [t(`y_${f}`), ...x.years.map((y) => r2(y[f]))]), [t("lgRange"), ...x.years.map((y) => `±${A.n(y.range)}`)], ...[...MONEY_ROWS, ...(pay ? PAY_ROWS : [])].map((f) => [t(`y_${f}`), ...x.years.map((y) => r2(y[f]))])] },
    { name: t("x_units"), widths: [...wide, 10, ...years.flatMap(() => [14, 14, 14, 14, 14]), 16], rows: [[...head, t("today"), ...years.flatMap((k) => ["hHere", "hNet", "hHires", "y_head", "hNeed"].map((c) => `${t(c)} ${A.end(k)}`)), ...(pay ? [t("costEach")] : [])],
      ...x.units.map((u, i) => [...unit(u), u.today, ...years.flatMap((_, k) => [r2(x.supply.here[k][i]), r2(x.after[k][i] - x.supply.here[k][i]), r2(x.hires[k][i]), r2(x.head[k][i]), r2(x.need[k][i])]), ...(pay ? [r2(u.cost)] : [])])] },
    { name: t("x_needs"), widths: [40, 90], rows: [[t("nNeeds"), t("howMany")], ...sc.demand.map((r) => [lineName(A, r), lineHow(A, r)])] },
    { name: t("x_moves"), widths: [44, 44, 14, 12, 14], rows: [[t("from"), t("to"), t("by"), t("planned"), t("found")], ...sc.moves.map((m, i) => [A.unit(A.unitOf(m.from)), A.unit(A.unitOf(m.to)), A.end(m.year), m.people, r2(x.done[i])])] },
    { name: t("x_scenarios"), widths: [30, 16, 16, 16, 18, 18], rows: [[t("scenario"), t("kpHires"), t("kpMoves"), t("y_over"), t("y_short"), t("kpOnce")], ...S.scenarios.map((k) => { const y = A.calc(k); return [k.name, r2(y.hired), r2(y.movedAll), r2(y.last.over), r2(y.last.short), r2(y.once)]; })] },
    { name: t("x_assumptions"), widths: [130], rows: [[t("nAssume")], ...assumptions(A).map((s) => [s]), [t("nLimits")], ...["nLimit1", "nLimit2", "nLimit3", "nLimit4"].map((k) => [t(k)])] },
  ];
  return sheets;
}

export function csv(A) {
  const it = A.i18n.lang === "it", sep = it ? ";" : ",", x = A.calc(), num = (v) => (it ? String(v).replace(".", ",") : String(v));
  const text = (s) => { const v = /^[=+\-@\t]/.test(s) ? `'${s}` : s; return /[",;\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v; };
  const rows = x.hires.flatMap((h, k) => x.units.flatMap((u, i) => (h[i] >= 0.05 ? [[addMonths(A.S.settings.snapshot, 12 * (k + 1)), text(u.country), text(u.site), text(u.department), text(u.split), num(r1(h[i])), num(A.how().months[u.country])]] : [])));
  return `\ufeff${[["year_end", "country", "site", "department", "level_or_role", "hires", "months_to_hire"], ...rows].map((r) => r.join(sep)).join("\r\n")}\r\n`;
}

// Whole people from fractions, keeping the total: the largest remainders get the units left over.
function whole(xs) {
  const down = xs.map(Math.floor), rest = Math.round(xs.reduce((a, b) => a + b, 0)) - down.reduce((a, b) => a + b, 0);
  xs.map((x, i) => [x - down[i], i]).sort((a, b) => b[0] - a[0] || a[1] - b[1]).slice(0, rest).forEach(([, i]) => { down[i]++; });
  return down;
}
// The plan's first year as a working file of the People budget: the same staff list and settings, this scenario's hires
// and turnover. The hires already replace the leavers, so the budget's own replacements are off.
export function budgetState(A) {
  const { S } = A, s = S.settings, x = A.calc(), sc = A.plan(), next = addMonths(s.snapshot, 0).split("-").map(Number), lastDay = new Date(Date.UTC(next[0], next[1], 0)).getUTCDate();
  const start = next[2] >= 15 || next[2] === lastDay ? [next[1] === 12 ? next[0] + 1 : next[0], (next[1] % 12) + 1] : [next[0], next[1]];
  const gone = new Set(A.staff.leavers.map((p) => p.line)), keep = S.file.rows.map((_, i) => !gone.has(S.file.lines?.[i] ?? i + 2)), end = addMonths(s.snapshot, 12);
  const counts = whole(x.hires[0]), mean = (g, f) => g.reduce((a, p) => a + p[f], 0) / g.length;
  const hires = x.units.flatMap((u, i) => {
    if (!counts[i]) return [];
    const like = [(p) => p.site === u.site && p.department === u.department && p.split === u.split, (p) => p.country === u.country && p.department === u.department, (p) => p.country === u.country, () => true];
    const g = like.map((f) => A.staff.people.filter((p) => p.base && f(p))).find((l) => l.length);
    const label = [A.sites().length > 1 ? u.site : "", u.split].filter(Boolean).join(" · ");
    return [{ on: true, role: label, country: u.country, department: u.department, count: counts[i], fte: 1, base: Math.round(mean(g, "base")), bonus: Math.round(mean(g, "bonus")), month: 7 }];
  });
  const known = Object.fromEntries(A.staff.people.filter((p) => p.exit && p.exit <= end).map((p) => [p.id, { end: p.exit }]));
  const past = A.past(), r = A.rates(), all = r.from === "file" ? past.all : r.late;
  const mapping = Object.fromEntries(["employee_id", "country", "department", "role", "level", "fte", "base_salary", "bonus", "hire_date", "contract_end"].filter((k) => S.mapping[k]).map((k) => [k, S.mapping[k]]));
  return { company: S.company, sample: false, file: { ...S.file, rows: S.file.rows.filter((_, i) => keep[i]), lines: S.file.rows.map((_, i) => S.file.lines?.[i] ?? i + 2).filter((_, i) => keep[i]) }, mapping, exclude: S.exclude, current: 0, cap: null, approved: null, actuals: {},
    scenarios: [{ name: sc.name, raises: [], hires, changes: known, freeze: 0, turnover: { rate: all * sc.exit_x, rates: Object.fromEntries(Object.entries(s.by).map(([d, v]) => [d, v * sc.exit_x])), replace: 0, lag: 2 } }],
    settings: { start, snapshot: 0, multiplier: s.multiplier, paid: s.paid, country: s.country, pln: s.pln, eurPln: s.eurPln, itCap: Boolean(s.own.IT_CAP), bonusFollows: true, own: s.own, flat: s.flat, costPerHire: s.costPerHire } };
}

export function render(A) {
  const { t, esc, $, S } = A, it = A.i18n.lang === "it", base = it ? "piano_personale" : "workforce_plan", file = (ext, name = base) => `${name}_${S.settings.snapshot}.${ext}`, pay = A.hasPay();
  const card = (k, sub, buttons, off) => `<div class="doc"><h3>${esc(t(k))}</h3><p>${esc(t(sub))}</p><div class="s-actions">${buttons.map(([id, label]) => `<button type="button" class="s-btn is-small" id="${id}" ${off ? "disabled" : ""}>${esc(t(label))}</button>`).join("")}</div></div>`;
  $("view-documents").innerHTML = `<div class="s-card"><h2>${esc(t("doTitle"))}</h2><p class="s-sub">${esc(t("doSub"))} ${esc(t("confidential"))}</p>
    <div class="docs">${card("dNote", "dNoteSub", [["d-read", "read"], ["d-word", "word"]])}${card("dExcel", "dExcelSub", [["d-excel", "download"]])}${card("dCsv", "dCsvSub", [["d-csv", "download"]])}${card("dBudget", pay ? "dBudgetSub" : "dBudgetNo", [["d-budget", "download"]], !pay)}${card("dPrint", "dPrintSub", [["d-print", "print"]])}</div>
    <div class="sheet" id="sheet" ${open ? "" : "hidden"}>${open ? toHtml(note(A)) : ""}</div></div>`;
  $("d-read").setAttribute("aria-expanded", String(open));
  $("d-read").addEventListener("click", () => { open = !open; render(A); $("d-read").focus(); if (open) $("sheet").scrollIntoView({ block: "start", behavior: "smooth" }); });
  $("d-word").addEventListener("click", () => A.download(writeDocx(note(A), { title: t("nTitle", { a: A.end(0), b: A.end(S.settings.horizon) }), lang: it ? "it-IT" : "en-GB" }), file("docx"), "application/vnd.openxmlformats-officedocument.wordprocessingml.document"));
  $("d-excel").addEventListener("click", () => A.download(writeXlsx(workbook(A)), file("xlsx"), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"));
  $("d-csv").addEventListener("click", () => A.download(new TextEncoder().encode(csv(A)), file("csv", it ? "assunzioni" : "hires"), "text/csv"));
  $("d-budget").addEventListener("click", () => A.ask(t("dBudget"), t("lBudgetP"), true, async (pw) => {
    if (pw.length < budgetFile.MIN_PASSWORD) throw new Error("short");
    if (pw !== $("password-2").value) throw new Error("different");
    A.download(await budgetFile.lock({ state: budgetState(A) }, pw), file("budget", it ? "budget_personale" : "people_budget"), "application/json");
  }));
  $("d-print").addEventListener("click", () => { A.go("plan"); setTimeout(() => print(), 60); });
}
