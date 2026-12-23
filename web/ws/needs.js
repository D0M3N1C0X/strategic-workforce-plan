// Section 3: how many people are needed at the end of each year. One line per department, site, or both; the most
// specific line decides.
import { owners } from "../plan.js";
import { countryOf } from "../budget/staff.js";
import { field, unit } from "./data.js";

const KINDS = ["pct", "heads", "work", "ratio"];
let adding = false;

export const lineName = (A, r) => [r.site, r.department, r.split].filter(Boolean).join(" · ") || A.t("everyone");
export const lineHow = (A, r) => {
  const { t } = A, H = A.years().map((k) => k - 1);
  if (r.kind === "pct") return t("lh_pct", { v: H.map((k) => A.signed(r.values[k] * 100, (x) => `${A.n(x, 1)}%`)).join(", ") });
  if (r.kind === "heads") return t("lh_heads", { v: H.map((k) => A.n(r.values[k])).join(", ") });
  return r.kind === "work" ? t("lh_work", { v: A.pct(r.volume), o: A.pct(r.output) }) : t("lh_ratio", { n: A.n(r.per, 1) });
};

export function render(A) {
  const { t, esc, $ } = A, sc = A.plan(), x = A.calc(), H = A.S.settings.horizon, own = owners(x.units, sc.demand);
  const sites = A.sites(), depts = A.departments(), splits = A.splits(), S = sites.length > 1, L = Boolean(A.S.settings.split);
  const pick = (f, list, r, k) => `<select data-f="${f}" id="d-${f}-${k}" aria-label="${esc(t(f))}"><option value="">${esc(t("all"))}</option>${list.map((v) => `<option ${v === r[f] ? "selected" : ""}>${esc(v)}</option>`).join("")}</select>`;
  const pc = (v) => Math.round(v * 1000) / 10;
  const how = (r, k) => (r.kind === "pct" || r.kind === "heads" ? A.years().map((y) => `<label>${esc(A.end(y))}<input type="number" class="tiny2" data-v="${y - 1}" id="d-v${y}-${k}" ${r.kind === "pct" ? 'min="-100" max="500" step="0.5"' : 'min="0" step="1"'} value="${r.kind === "pct" ? pc(r.values[y - 1]) : r.values[y - 1]}">${r.kind === "pct" ? "%" : ""}</label>`).join("")
    : r.kind === "work" ? ["volume", "output"].map((f) => `<label>${esc(t(f))}<input type="number" class="tiny2" data-n="${f}" id="d-${f}-${k}" min="-90" max="500" step="0.5" value="${pc(r[f])}">%</label>`).join("")
      : `<label>${esc(t("onePer"))}<input type="number" class="tiny2" data-n="per" id="d-per-${k}" min="0.5" step="0.5" value="${r.per}">${esc(t("othersIn"))}</label>`);
  const effect = (k) => { const mine = own.flatMap((o, i) => (o === k ? [i] : [])), at = (v) => mine.reduce((s, i) => s + v[i], 0); return mine.length ? `<b>${A.n(at(x.units.map((u) => u.today)))} → ${A.n(at(x.need[H - 1]))}</b>` : `<small>${esc(t("lineIdle"))}</small>`; };
  const row = (r, k) => `<tr data-k="${k}">${S ? `<td class="l" data-l="${esc(t("site"))}">${pick("site", sites, r, k)}</td>` : ""}<td class="l" data-l="${esc(t("department"))}">${pick("department", depts, r, k)}</td>${L ? `<td class="l" data-l="${esc(t(`sp1_${A.S.settings.split}`))}">${pick("split", splits, r, k)}</td>` : ""}
    <td class="l" data-l="${esc(t("howMany"))}"><select data-f="kind" id="d-kind-${k}" aria-label="${esc(t("howMany"))}">${KINDS.map((v) => `<option value="${v}" ${v === r.kind ? "selected" : ""}>${esc(t(`dk_${v}`))}</option>`).join("")}</select></td>
    <td data-l="${esc(t("values"))}"><span class="how">${how(r, k)}</span></td><td data-l="${esc(t("todayEnd", { d: A.end(H) }))}"><span>${effect(k)}</span></td><td><button type="button" class="s-btn is-link" data-del aria-label="${esc(t("remove"))}: ${esc(lineName(A, r))}">×</button></td></tr>`;
  const sums = (f, title) => { const today = A.sumBy(x, f, x.units.map((u) => u.today)), y = x.need.map((v) => A.sumBy(x, f, v)); if (today.size < 2) return ""; const tot = (m) => [...m.values()].reduce((a, b) => a + b, 0);
    return `<h3>${esc(title)}</h3><div class="s-table-wrap"><table class="s-table"><tr><th class="l">${esc(title)}</th><th>${esc(t("today"))}</th>${A.years().map((k) => `<th>${esc(A.end(k))}</th>`).join("")}<th>${esc(t("diff"))}</th></tr>${[...today].map(([k, v]) => `<tr><td class="l">${esc(k)}</td><td>${A.n(v)}</td>${y.map((m) => `<td>${A.n(m.get(k))}</td>`).join("")}<td>${A.signed(y[H - 1].get(k) - v)}</td></tr>`).join("")}<tr class="tot"><td class="l">${esc(t("total"))}</td><td>${A.n(tot(today))}</td>${y.map((m) => `<td>${A.n(tot(m))}</td>`).join("")}<td>${A.signed(tot(y[H - 1]) - tot(today))}</td></tr></table></div>`; };
  const F = (...a) => field(A, ...a), dl = (id, list) => `<datalist id="${id}">${list.map((v) => `<option value="${esc(v)}">`).join("")}</datalist>`;
  const form = adding ? `<form id="nu" class="s-card" novalidate><h2>${esc(t("nuTitle"))}</h2><p class="s-sub">${esc(t("nuSub"))}</p><div class="s-fields">
    ${F("nu-country", t("country"), `<input id="nu-country" list="nu-c" maxlength="40" value="${esc(A.country(A.countries()[0]))}">${dl("nu-c", ["IT", "PL", "DE", "ES"].map((c) => t(c)))}`)}${F("nu-site", t("site"), `<input id="nu-site" list="nu-s" maxlength="60">${dl("nu-s", sites)}`)}${F("nu-department", t("department"), `<input id="nu-department" list="nu-d" maxlength="60">${dl("nu-d", depts)}`)}
    ${L ? F("nu-split", t(`sp1_${A.S.settings.split}`), `<input id="nu-split" list="nu-l" maxlength="60">${dl("nu-l", splits)}`) : ""}${F("nu-heads", t("nuHeads", { d: A.end(H) }), `<input type="number" id="nu-heads" min="1" step="1" value="10">`, t("nuHeadsSub"))}${A.hasPay() ? F("nu-cost", t("nuCost"), unit(`<input type="number" id="nu-cost" min="0" step="1000">`, "€"), t("nuCostSub")) : ""}</div>
    <div class="s-msg is-error" id="nu-error" role="alert"></div><div class="s-actions"><button type="submit" class="s-btn is-primary">${esc(t("nuAdd"))}</button><button type="button" class="s-btn" id="nu-cancel">${esc(t("lCancel"))}</button></div></form>` : "";
  $("view-needs").innerHTML = `<div class="s-card"><h2>${esc(t("neTitle"))}</h2><p class="s-sub">${esc(t("neSub"))}</p>
    <div class="s-table-wrap"><table class="s-table cards edit"><tr>${S ? `<th class="l">${esc(t("site"))}</th>` : ""}<th class="l">${esc(t("department"))}</th>${L ? `<th class="l">${esc(t(`sp1_${A.S.settings.split}`))}</th>` : ""}<th class="l">${esc(t("howMany"))}</th><th></th><th>${esc(t("todayEnd", { d: A.end(H) }))}</th><th></th></tr>${sc.demand.map(row).join("")}</table></div>
    <div class="s-actions"><button type="button" class="s-btn" id="d-add">${esc(t("addLine"))}</button><button type="button" class="s-btn" id="d-new" ${adding ? "disabled" : ""}>${esc(t("addUnit"))}</button></div><p class="note">${esc(t("neNote"))}</p></div>${form}
    <div class="s-card"><h2>${esc(t("neSum"))}</h2>${sums("department", t("department"))}${S ? sums("site", t("site")) : ""}${x.units.length < 2 ? `<p>${A.n(x.today)} → ${A.n(x.last.need)}</p>` : ""}</div>
    <div class="run"><button type="button" class="s-btn is-primary" id="ne-go">${esc(t("neGo"))}</button></div>`;

  document.querySelectorAll("#view-needs tr[data-k]").forEach((tr) => {
    const k = +tr.dataset.k, r = sc.demand[k];
    tr.addEventListener("change", (e) => {
      const { f, v, n } = e.target.dataset, val = +e.target.value, ok = e.target.value !== "" && Number.isFinite(val);
      if (f === "kind") {
        const mine = own.flatMap((o, i) => (o === k ? [i] : [])), now = Math.round(mine.reduce((s, i) => s + x.units[i].today, 0));
        const { site, department, split } = r;
        sc.demand[k] = { site, department, split, kind: e.target.value, ...{ pct: { values: Array(A.YEARS).fill(0) }, heads: { values: Array(A.YEARS).fill(now) }, work: { volume: 0, output: 0 }, ratio: { per: Math.max(0.5, Math.round((x.today - now) / Math.max(1, now) * 2) / 2) } }[e.target.value] };
      } else if (f) r[f] = e.target.value;
      else if (v !== undefined && ok) {
        const y = +v, to = r.kind === "pct" ? Math.max(-1, val / 100) : Math.max(0, val);
        // the last year on show also stands for the ones that are not
        for (let j = y; j < (y === H - 1 ? A.YEARS : y + 1); j++) r.values[j] = to;
      } else if (n && ok) r[n] = n === "per" ? Math.max(0.5, val) : Math.max(-0.9, val / 100);
      A.redraw();
    });
    tr.querySelector("[data-del]").addEventListener("click", () => {
      sc.demand.splice(k, 1);
      sc.units = sc.units.filter((u) => sc.demand.some((d) => d.kind === "heads" && d.site === u.site && d.department === u.department && d.split === u.split));
      A.changed(); A.render(); ($(`d-kind-${Math.min(k, sc.demand.length - 1)}`) ?? $("d-add")).focus();
    });
  });
  $("d-add").addEventListener("click", () => { sc.demand.push({ site: S ? sites[0] : "", department: depts[0] ?? "", split: "", kind: "pct", values: Array(A.YEARS).fill(0) }); A.changed(); A.render(); $(`d-${S ? "site" : "department"}-${sc.demand.length - 1}`).focus(); });
  $("d-new").addEventListener("click", () => { adding = true; A.render(); $("nu-site").focus(); });
  $("nu-cancel")?.addEventListener("click", () => { adding = false; A.render(); $("d-new").focus(); });
  $("nu")?.addEventListener("submit", (e) => {
    e.preventDefault();
    const get = (id) => ($(id)?.value ?? "").trim(), country = countryOf(get("nu-country")), site = get("nu-site"), department = get("nu-department"), split = L ? get("nu-split") : "", n = Math.round(+get("nu-heads"));
    const where = [...A.staff.people, ...sc.units].find((p) => p.site === site), key = (u) => u.site === site && u.department === department && u.split === split;
    const wrong = !country || !site || !department || (L && !split) || !(n > 0) ? "nuMissing" : where && where.country !== country ? "nuCountry" : x.units.some(key) ? "nuThere" : "";
    if (wrong) { $("nu-error").textContent = t(wrong, { s: site, c: where ? A.country(where.country) : "" }); $("nu-error").className = "s-msg is-error is-shown"; return; }
    const cost = +get("nu-cost");
    sc.units.push({ country, site, department, split, cost: cost > 0 ? cost : null });
    sc.demand.push({ site, department, split, kind: "heads", values: Array.from({ length: A.YEARS }, (_, k) => Math.round((n * Math.min(k + 1, H)) / H)) });
    adding = false;
    A.changed(); A.render(); $(`d-v1-${sc.demand.length - 1}`).focus();
  });
  $("ne-go").addEventListener("click", () => A.go("moves"));
}
