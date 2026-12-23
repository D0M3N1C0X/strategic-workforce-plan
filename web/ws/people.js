// Section 2: who is in the company, how many leave in a year, who gets near the pension age. Counts only, no names.
import { columns } from "../charts.js";
import { addMonths, yearsBetween } from "../plan.js";
import { field, unit } from "./data.js";

export const kpi = (A, k, v, sub = "", lead = false, cls = "") => `<div class="s-kpi${lead ? " is-lead" : ""}"><span class="k">${A.esc(k)}</span><div class="v ${cls}">${A.esc(v)}</div>${sub ? `<small>${A.esc(sub)}</small>` : ""}</div>`;
const ageOf = (A, p) => (p.birth ? yearsBetween(p.birth, A.S.settings.snapshot) : null);
let openBy = false;

// How the turnover rate was found, in one sentence; the note and the page use the same one.
export function rateSays(A) {
  const { t } = A, r = A.rates(), p = A.past();
  if (r.from === "own") return t("rtOwn");
  if (r.from === "example") return t(A.S.mapping.exit_date ? "rtFew" : "rtNone", { n: A.n(p.leavers) });
  return t(p.split ? "rtFile" : "rtFileOne", { n: A.n(p.leavers), a: A.pct(p.all), f: A.pct(p.first), l: A.pct(p.late) });
}
export function testSays(A) {
  const b = A.past().test, { t } = A;
  return b ? t(b.actual >= b.low && b.actual <= b.high ? "btIn" : "btOut", { m: b.months, d: A.date(b.from), e: A.n(b.expected), l: A.n(b.low), h: A.n(b.high), a: A.n(b.actual) }) : "";
}

export function render(A) {
  const { t, esc, $, S } = A, s = S.settings, all = A.staff.people, r = A.rates(), p = A.past(), end = addMonths(s.snapshot, 12 * s.horizon), n = all.length;
  const ages = all.map((x) => ageOf(A, x)).filter((x) => x !== null), pens = A.pensions(), ending = all.filter((x) => x.contract_end && x.contract_end <= end), aged = ages.length > 0;
  const bins = Array.from({ length: 11 }, (_, i) => ages.filter((a) => (i === 0 ? a < 20 : i === 10 ? a >= 65 : a >= 15 + i * 5 && a < 20 + i * 5)).length), names = ["<20", ...Array.from({ length: 9 }, (_, i) => `${20 + i * 5}–${24 + i * 5}`), "65+"];
  const chart = aged ? columns({ labels: names.map((x) => x.split("–")[0]), values: bins, marked: (i) => i >= 8, fmt: A.n, title: t("chAges"), esc, tip: (i) => `${names[i]}: ${A.n(bins[i])}` }) : "";
  const pc = (x) => Math.round(x * 1000) / 10;
  const by = A.departments().filter((d) => all.some((x) => x.department === d));
  const F = (...a) => field(A, ...a), num = (id, v, extra = "") => unit(`<input type="number" id="${id}" min="0" max="100" step="0.1" value="${v}" ${extra}>`, "%");
  const others = A.countries().filter((c) => !["IT", "PL", "DE", "ES"].includes(c));
  const table = (key, title) => { const names2 = key === "site" ? A.sites() : by; if (names2.length < 2) return ""; return `<h3>${esc(title)}</h3><div class="s-table-wrap"><table class="s-table"><tr><th class="l">${esc(title)}</th><th>${esc(t("people"))}</th>${aged ? `<th>${esc(t("avgAge"))}</th><th>${esc(t("over55"))}</th><th>${esc(t("pension", { y: s.horizon }))}</th>` : ""}${S.mapping.hire_date ? `<th>${esc(t("firstYear"))}</th>` : ""}${S.mapping.contract_end ? `<th>${esc(t("ending"))}</th>` : ""}</tr>
    ${names2.map((d) => { const g = all.filter((x) => x[key] === d), a = g.map((x) => ageOf(A, x)).filter((x) => x !== null); if (!g.length) return ""; return `<tr><td class="l">${esc(d)}</td><td>${A.n(g.length)}</td>${aged ? `<td>${a.length ? A.n(a.reduce((x, y) => x + y, 0) / a.length, 1) : "–"}</td><td>${a.length ? A.pct(a.filter((x) => x >= 55).length / a.length, 0) : "–"}</td><td>${A.n(pens.filter((x) => x[key] === d).length)}</td>` : ""}${S.mapping.hire_date ? `<td>${A.pct(g.filter((x) => x.hire && x.hire > addMonths(s.snapshot, -12)).length / g.length, 0)}</td>` : ""}${S.mapping.contract_end ? `<td>${A.n(ending.filter((x) => x[key] === d).length)}</td>` : ""}</tr>`; }).join("")}</table></div>`; };
  $("view-people").innerHTML = `<h1 class="view-title">${esc(t("peTitle", { d: A.date(s.snapshot) }))}</h1>
    <div class="s-kpis">${kpi(A, t("kpToday"), A.n(n), t("kpTodaySub", { s: A.n(A.sites().length), d: A.n(by.length) }), true)}${kpi(A, t("kpTurnover"), r.from === "file" ? A.pct(p.all) : "–", r.from === "file" ? t("kpTurnoverSub", { n: A.n(p.leavers) }) : t("kpTurnoverNo"))}
      ${kpi(A, t("kpPension", { y: s.horizon }), aged ? A.n(pens.length) : "–", aged ? A.pct(pens.length / n) : t("kpPensionNo"))}${kpi(A, t("kpEnding", { y: s.horizon }), S.mapping.contract_end ? A.n(ending.length) : "–", S.mapping.contract_end ? t("kpEndingSub") : t("kpEndingNo"))}</div>
    <div class="s-card"><h2>${esc(t("rtTitle"))}</h2><p class="s-sub" id="rt-say">${esc(rateSays(A))}</p>${testSays(A) ? `<p class="note" id="bt-say">${esc(testSays(A))}</p>` : ""}
      <div class="s-fields">${F("r-late", t("rLate"), num("r-late", pc(r.late)), t("rLateSub"))}${F("r-first", t("rFirst"), num("r-first", pc(r.first)), t("rFirstSub"))}
      ${S.mapping.contract_end ? F("r-renew", t("rRenew"), num("r-renew", pc(s.renew)), t("rRenewSub", { n: A.n(ending.length) })) : ""}
      ${aged ? F("r-retire", t("rRetire"), `<select id="r-retire"><option value="off" ${s.retire.on ? "" : "selected"}>${esc(t("reOff"))}</option>${[-3, -2, -1, 0, 1, 2, 3].map((k) => `<option value="${k}" ${s.retire.on && s.retire.shift === k ? "selected" : ""}>${esc(k ? t(k < 0 ? "reBefore" : "reAfter", { n: Math.abs(k) }) : t("reAt"))}</option>`).join("")}</select>`, t("rRetireSub")) : ""}
      ${aged ? others.map((c, i) => F(`r-age-${i}`, t("rAge", { c }), `<input type="number" id="r-age-${i}" data-age="${esc(c)}" min="50" max="75" step="0.5" value="${s.retire.ages[c] ?? ""}">`, t("rAgeSub"))).join("") : ""}</div>
      ${s.rates && p.enough ? `<div class="s-actions"><button type="button" class="s-btn is-small" id="r-back">${esc(t("rBack"))}</button></div>` : ""}
      ${by.length > 1 ? `<details class="more" id="by" ${openBy || Object.keys(s.by).length ? "open" : ""}><summary>${esc(t("rBy"))}</summary><p class="note">${esc(t("rByNote"))}</p><div class="s-fields">${by.map((d, i) => F(`by-${i}`, d, num(`by-${i}`, s.by[d] === undefined ? "" : pc(s.by[d]), `data-by="${esc(d)}" placeholder="${pc(r.late)}"`))).join("")}</div></details>` : ""}</div>
    ${aged ? `<div class="s-card"><h2>${esc(t("chAges"))}</h2>${chart}<div class="legend"><span><i style="background:var(--here)"></i>${esc(t("under55"))}</span><span><i style="background:var(--hire)"></i>${esc(t("from55"))}</span></div><p class="note">${esc(t("agesNote"))}</p></div>` : ""}
    ${by.length > 1 || A.sites().length > 1 ? `<div class="s-card"><h2>${esc(t("whoWhere"))}</h2>${table("department", t("department"))}${table("site", t("site"))}</div>` : ""}
    <div class="run"><button type="button" class="s-btn is-primary" id="pe-go">${esc(t("peGo"))}</button></div>`;
  const on = (id, fn) => $(id)?.addEventListener("change", (e) => { fn(e.target); A.redraw(true); }), share = (e) => Math.min(100, Math.max(0, +e.value)) / 100;
  on("r-late", (e) => { s.rates = { late: share(e), first: Math.max(share(e), r.first) }; });
  on("r-first", (e) => { s.rates = { late: r.late, first: share(e) }; });
  on("r-renew", (e) => { s.renew = share(e); });
  on("r-retire", (e) => { s.retire.on = e.value !== "off"; if (s.retire.on) s.retire.shift = +e.value; });
  document.querySelectorAll("[data-age]").forEach((x) => x.addEventListener("change", () => { if (+x.value >= 50 && +x.value <= 75) s.retire.ages[x.dataset.age] = +x.value; else delete s.retire.ages[x.dataset.age]; A.redraw(true); }));
  document.querySelectorAll("[data-by]").forEach((x) => x.addEventListener("change", () => { if (x.value === "") delete s.by[x.dataset.by]; else s.by[x.dataset.by] = share(x); A.redraw(true); }));
  $("by")?.addEventListener("toggle", (e) => { openBy = e.target.open; });
  $("r-back")?.addEventListener("click", () => { s.rates = null; A.changed(true); A.render(); $("r-late").focus(); });
  $("pe-go").addEventListener("click", () => A.go("needs"));
}
