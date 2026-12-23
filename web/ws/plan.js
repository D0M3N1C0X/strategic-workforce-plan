// Section 5: the plan on one page: who is still here, who is needed, who moves, who to hire and what it costs.
import { stack, waterfall } from "../charts.js";
import { field } from "./data.js";
import { kpi } from "./people.js";

let group = "department";
export const CAUSES = ["turnover", "retirement", "contract", "known"];

export function sentence(A, x = A.calc()) {
  const { t } = A, H = A.S.settings.horizon, r = x.last.range, parts = [t("sayStay", { t: A.n(x.today), n: H, s: A.n(x.last.here), l: A.n(Math.max(0, x.last.here - r)), h: A.n(Math.min(x.today, x.last.here + r)) })];
  parts.push(x.hired >= 0.5 ? A.many("sayHire", x.hired, { d: A.end(H, "long"), n: A.n(x.last.need), h: A.n(x.hired), m: x.movedAll >= 0.5 ? A.many("sayMove", x.movedAll) : "" }) : t("sayNoHire", { d: A.end(H, "long"), n: A.n(x.last.need) }));
  if (x.last.short >= 0.5) parts.push(A.many("sayShort", x.last.short));
  if (x.last.over >= 0.5) parts.push(A.many("sayOver", x.last.over));
  return parts.join(" ");
}

// One row per unit, or per department or site: today, still here, moves, hires, end, need.
export function byGroup(A, x, f) {
  const H = A.S.settings.horizon, sum = (v) => A.sumBy(x, f, v), n = x.units.length, zero = Array(n).fill(0);
  const net = zero.map((_, i) => x.after[H - 1][i] - x.supply.here[H - 1][i]), hires = zero.map((_, i) => x.hires.reduce((s, h) => s + h[i], 0));
  const diff = zero.map((_, i) => x.head[H - 1][i] - x.need[H - 1][i]);
  const cols = { today: x.units.map((u) => u.today), here: x.supply.here[H - 1], net, hires, head: x.head[H - 1], need: x.need[H - 1], over: diff.map((d) => Math.max(0, d)), short: diff.map((d) => Math.max(0, -d)) };
  const by = Object.fromEntries(Object.entries(cols).map(([k, v]) => [k, sum(v)]));
  return [...by.today.keys()].map((name) => ({ name, ...Object.fromEntries(Object.keys(cols).map((k) => [k, by[k].get(name)])) }));
}
export const YEAR_ROWS = [["here", 1], ["turnover", 0, -1], ["retirement", 0, -1], ["contract", 0, -1], ["known", 0, -1], ["need", 1], ["gap", 0], ["moves", 0], ["hires", 1], ["head", 1], ["over", 0], ["short", 0]];
export const MONEY_ROWS = ["recruiting", "moving", "cover"], PAY_ROWS = ["payroll", "over_cost"];

export function render(A) {
  const { t, esc, $ } = A, sc = A.plan(), x = A.calc(), H = A.S.settings.horizon, Y = x.years, last = x.last, pay = A.hasPay();
  const labels = [A.end(0), ...A.years().map((k) => A.end(k))], here = [x.today, ...Y.map((y) => y.here)], hires = [0, ...Y.map((y) => y.head - y.here)], need = [x.today, ...Y.map((y) => y.need)], range = [0, ...Y.map((y) => y.range)];
  const chart = stack({ labels, here, hires, need, range, fmt: A.n, title: t("chPlan"), esc, tip: (i) => [labels[i], `${t("lgHere")}: ${A.n(here[i])}`, i ? `${t("lgRange")}: ${A.n(Math.max(0, here[i] - range[i]))}–${A.n(Math.min(x.today, here[i] + range[i]))}` : "", i ? `${t("lgHires")}: ${A.n(hires[i])}` : "", i ? `${t("lgNeed")}: ${A.n(need[i])}` : ""].filter(Boolean).join("\n") });
  const steps = [{ label: t("wToday"), value: x.today, whole: true, color: "here" }, ...CAUSES.filter((c) => x.left[c] >= 0.5).map((c) => ({ label: t(`y_${c}`), value: -x.left[c], color: "need" })), { label: t("wHere"), value: last.here, whole: true, color: "here" }, { label: t("wHires"), value: last.head - last.here, color: "hire" }, { label: t("wEnd", { d: A.end(H) }), value: last.head, whole: true, color: "here" }];
  const show = ([f]) => !["contract", "known", "retirement", "moves", "over", "short"].includes(f) || Y.some((y) => y[f] >= 0.05);
  const cell = (v, s) => (Math.abs(v) < 0.5 ? '<span class="zero">0</span>' : s < 0 ? A.n(-v) : A.n(v));
  const yearly = `<div class="s-table-wrap"><table class="s-table"><tr><th class="l"></th>${A.years().map((k) => `<th>${esc(A.end(k))}</th>`).join("")}</tr>${YEAR_ROWS.filter(show).map(([f, main, sign]) => `<tr class="${main ? "head" : "sub"}"><td class="l">${esc(t(`y_${f}`))}</td>${Y.map((y) => `<td>${cell(y[f], sign)}</td>`).join("")}</tr>`).join("")}</table></div>`;
  const money = [...MONEY_ROWS.filter((f) => f === "recruiting" || Y.some((y) => y[f] >= 0.5)), ...(pay ? PAY_ROWS : [])];
  const costs = `<div class="s-table-wrap"><table class="s-table"><tr><th class="l"></th>${A.years().map((k) => `<th>${esc(A.end(k))}</th>`).join("")}<th>${esc(t("total"))}</th></tr>${money.map((f) => `<tr class="${f === "payroll" ? "head" : ""}"><td class="l">${esc(t(`y_${f}`))}</td>${Y.map((y) => `<td>${A.E(y[f])}</td>`).join("")}<td>${f === "payroll" ? "" : `<b>${A.E(Y.reduce((s, y) => s + y[f], 0))}</b>`}</td></tr>`).join("")}</table></div>`;
  const groups = ["department", ...(A.sites().length > 1 ? ["site", "unit"] : A.S.settings.split ? ["unit"] : [])];
  if (!groups.includes(group)) group = "department";
  const rows = byGroup(A, x, group), tot = Object.fromEntries(["today", "here", "net", "hires", "head", "need", "over", "short"].map((k) => [k, rows.reduce((s, r) => s + r[k], 0)]));
  const line = (r, cls = "") => `<tr class="${cls}"><td class="l sticky">${esc(r.name)}</td><td>${A.n(r.today)}</td><td>${A.n(r.here)}</td><td>${Math.abs(r.net) < 0.5 ? '<span class="zero">0</span>' : A.signed(r.net)}</td><td><b>${A.n(r.hires)}</b></td><td>${A.n(r.head)}</td><td>${A.n(r.need)}</td><td>${r.over >= 0.5 ? `<span class="s-pill is-medium">${esc(t("overN", { n: A.n(r.over) }))}</span> ` : ""}${r.short >= 0.5 ? `<span class="s-pill is-high">${esc(t("shortN", { n: A.n(r.short) }))}</span>` : ""}</td></tr>`;
  const F = (...a) => field(A, ...a);
  $("view-plan").innerHTML = `<h1 class="view-title">${esc(t("plTitle", { a: A.end(0), b: A.end(H) }))}</h1>
    <div class="s-kpis is-six">${kpi(A, t("kpHires"), A.n(x.hired), t("kpHiresSub", { n: A.n(x.hired / (12 * H), x.hired / (12 * H) < 10 ? 1 : 0) }), true)}${kpi(A, t("kpHere"), A.n(last.here), t("kpHereSub", { p: A.pct(last.here / x.today, 0), t: A.n(x.today) }))}${kpi(A, t("kpNeed", { d: A.end(H) }), A.n(last.need), t("kpNeedSub", { n: A.signed(last.need - x.today) }))}
      ${kpi(A, t("kpMoves"), A.n(x.movedAll), x.movedAll >= 0.5 ? t("kpMovesSub", { x: A.M(x.moving) }) : t("kpMovesNo"))}${kpi(A, t("kpOver"), A.n(last.over), last.over >= 0.5 && pay ? t("kpOverSub", { x: A.M(last.over_cost) }) : "")}${kpi(A, t("kpOnce"), A.M(x.once), t("kpOnceSub"))}</div>
    <div class="s-card"><p class="say" id="say">${esc(sentence(A, x))}</p>${x.today < 60 ? `<p class="note" id="small-note">${esc(t("smallNote"))}</p>` : ""}
      <div class="row no-print" style="margin-top:20px">${F("pl-exit", t("plExit"), `<select id="pl-exit">${[0.6, 0.7, 0.8, 0.9, 1, 1.1, 1.2, 1.3, 1.5].map((v) => `<option value="${v}" ${v === sc.exit_x ? "selected" : ""}>${esc(v === 1 ? t("asToday") : t(v < 1 ? "lessBy" : "moreBy", { p: A.pct(Math.abs(v - 1), 0) }))}</option>`).join("")}</select>`, t("plExitSub"))}${F("pl-max", t("plMax"), `<input type="number" id="pl-max" min="0" step="1" value="${sc.max_hires || ""}" placeholder="${esc(t("noLimit"))}">`, t("plMaxSub"))}</div></div>
    <div class="split"><div class="s-card"><h2>${esc(t("chPlan"))}</h2>${chart}<div class="legend"><span><i style="background:var(--here)"></i>${esc(t("lgHere"))}</span><span><i style="background:var(--hire)"></i>${esc(t("lgHires"))}</span><span><i class="need"></i>${esc(t("lgNeed"))}</span><span><i class="band"></i>${esc(t("lgRange"))}</span></div></div>
      <div class="s-card"><h2>${esc(t("chWhy"))}</h2>${waterfall({ steps, fmt: A.n, signed: A.signed, title: t("chWhy"), esc })}</div></div>
    <div class="s-card"><h2>${esc(t("tbWhere"))}</h2>${groups.length > 1 ? `<div class="seg no-print" role="group" aria-label="${esc(t("tbWhere"))}">${groups.map((g) => `<button type="button" data-g="${g}" id="g-${g}" aria-pressed="${g === group}">${esc(t(`g_${g}`))}</button>`).join("")}</div>` : ""}
      <div class="s-table-wrap"><table class="s-table"><tr><th class="l sticky">${esc(t(`g_${group}`))}</th><th>${esc(t("today"))}</th><th>${esc(t("hHere"))}</th><th>${esc(t("hNet"))}</th><th>${esc(t("hHires"))}</th><th>${esc(A.end(H))}</th><th>${esc(t("hNeed"))}</th><th></th></tr>${rows.map((r) => line(r)).join("")}${rows.length > 1 ? line({ name: t("total"), ...tot }, "tot") : ""}</table></div><p class="note">${esc(t("tbNote"))}</p></div>
    <div class="s-card"><h2>${esc(t("tbYears"))}</h2>${yearly}<p class="note">${esc(t("yearsNote"))}</p></div>
    <div class="s-card"><h2>${esc(t("tbCosts"))}</h2>${costs}<p class="note">${esc(t(pay ? "costsSay" : "costsNoPay"))}</p></div>`;
  $("pl-exit").addEventListener("change", (e) => { sc.exit_x = +e.target.value; A.redraw(); });
  $("pl-max").addEventListener("change", (e) => { sc.max_hires = +e.target.value > 0 ? Math.round(+e.target.value) : 0; A.redraw(); });
  document.querySelectorAll("[data-g]").forEach((b) => b.addEventListener("click", () => { group = b.dataset.g; A.render(); $(`g-${group}`).focus({ preventScroll: true }); }));
}
