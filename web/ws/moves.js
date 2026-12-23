// Section 4: people over the need in one place, missing in another. The page proposes, the employer decides.
import { key, moveCost, suggest } from "../plan.js";
import { field, unit } from "./data.js";

const KINDS = ["site", "abroad", "retrain"];
export const LAW = { IT: "https://www.brocardi.it/codice-civile/libro-quinto/titolo-ii/capo-i/sezione-iii/art2103.html", PL: "https://arslege.pl/kodeks-pracy/k10/a1201/",
  DE: "https://www.dejure.org/gesetze/BetrVG/99.html", ES: "https://www.conceptosjuridicos.com/articulos/estatuto-de-los-trabajadores-articulo-40/" };
// The rules worth a look for the moves in hand: transfers between sites of one country, and moves abroad.
export function laws(A, moves) {
  const inside = [...new Set(moves.filter((m) => m.from[0] === m.to[0] && m.from[1] !== m.to[1]).map((m) => m.from[0]))].sort();
  return [...inside.filter((c) => LAW[c]).map((c) => [A.country(c), A.t(`law_${c}`), LAW[c]]), ...(moves.some((m) => m.from[0] !== m.to[0]) ? [[A.t("abroad"), A.t("law_abroad"), ""]] : [])];
}

// What the moves change over the whole plan, against the same plan without them.
export function effect(A) {
  const sc = A.plan(), x = A.calc();
  if (!x.movedAll) return null;
  const none = A.runWith({ ...sc, moves: [] }).years, all = (f) => none.reduce((s, y) => s + y[f], 0);
  return { hires: all("hires") - x.hired, once: all("recruiting") + all("moving") + all("cover") - x.once, over: all("over_cost") - x.overCost };
}
export function effectSays(A, e = effect(A)) {
  const { t } = A;
  if (!e) return "";
  return [A.many("efHires", Math.max(0, e.hires)), t(e.once >= 0 ? "efOnce" : "efOnceMore", { x: A.M(Math.abs(e.once)) }), A.hasPay() ? t("efOver", { x: A.M(Math.max(0, e.over)) }) : ""].filter(Boolean).join(" ");
}

export function render(A) {
  const { t, esc, $, S } = A, sc = A.plan(), x = A.calc(), s = S.settings, units = x.units, H = s.horizon;
  const ideas = suggest(A.staff.people, A.how(), A.planOf(sc), s.allow, s.accept, s.split);
  const last = x.last, name = (k) => A.unit(A.unitOf(k)), id = (k) => esc(JSON.stringify(k)), at = new Map(units.map((u, i) => [JSON.stringify(key(u)), u]));
  const costOf = (m) => moveCost(at.get(JSON.stringify(m.from)), at.get(JSON.stringify(m.to)), A.how());
  const select = (f, m, k) => `<select data-f="${f}" id="m-${f}-${k}" aria-label="${esc(t(f))}">${units.map((u) => `<option value="${id(key(u))}" ${JSON.stringify(m[f]) === JSON.stringify(key(u)) ? "selected" : ""}>${esc(A.unit(u))}</option>`).join("")}</select>`;
  const row = (m, k) => { const n = x.done[k], known = at.has(JSON.stringify(m.from)) && at.has(JSON.stringify(m.to)); return `<tr data-k="${k}"><td class="l" data-l="${esc(t("from"))}">${select("from", m, k)}</td><td class="l" data-l="${esc(t("to"))}">${select("to", m, k)}</td>
    <td data-l="${esc(t("by"))}"><select data-f="year" id="m-year-${k}" aria-label="${esc(t("by"))}">${A.years().map((y) => `<option value="${y}" ${y === m.year ? "selected" : ""}>${esc(A.end(y))}</option>`).join("")}</select></td>
    <td data-l="${esc(t("people"))}"><span><input type="number" class="tiny" data-f="people" id="m-people-${k}" min="1" step="1" value="${m.people}" aria-label="${esc(t("people"))}">${n < m.people - 0.05 ? `<small class="neg">${esc(t("onlyN", { n: A.n(n, n < 10 ? 1 : 0) }))}</small>` : ""}</span></td>
    <td data-l="${esc(t("cost"))}">${known ? A.E(costOf(m) * n) : "–"}</td><td><button type="button" class="s-btn is-link" data-del aria-label="${esc(t("remove"))}: ${esc(name(m.from))} → ${esc(name(m.to))}">×</button></td></tr>`; };
  const F = (...a) => field(A, ...a), say = effectSays(A), rules = laws(A, [...sc.moves, ...ideas]);
  // both sides of the last year, when moves are worth a look
  const over = units.map((u, i) => [u, x.head[H - 1][i] - x.need[H - 1][i]]).filter(([, v]) => v >= 0.5).sort((a, b) => b[1] - a[1]);
  $("view-moves").innerHTML = `<div class="s-card"><h2>${esc(t("moTitle"))}</h2><p class="s-sub">${esc(t("moSub"))}</p>
      <p class="say" id="mo-say">${esc(last.over >= 0.5 ? t("moOver", { n: A.n(last.over), d: A.end(H, "long"), w: over.slice(0, 3).map(([u, v]) => `${A.unit(u)} (${A.n(v)})`).join(", ") }) : t("moNoOver", { d: A.end(H, "long") }))}</p></div>
    <div class="s-card"><h2>${esc(t("idTitle"))}</h2><p class="s-sub">${esc(t("idSub"))}</p>
      <div class="kinds" role="group" aria-label="${esc(t("idTitle"))}">${KINDS.map((k) => `<label class="check"><input type="checkbox" id="k-${k}" data-kind="${k}" ${s.allow.includes(k) ? "checked" : ""}><span>${esc(t(`mk_${k}`))}</span></label>`).join("")}</div>
      <div class="s-fields">${F("mo-accept", t("accept"), unit(`<input type="number" id="mo-accept" min="0" max="100" step="5" value="${Math.round(s.accept * 100)}">`, "%"), t("acceptSub"))}</div>
      ${ideas.length ? `<ul class="ideas">${ideas.map((m, k) => `<li><b class="n">${A.n(m.people)}</b><span>${esc(name(m.from))} <span class="arrow" aria-hidden="true">→</span><span class="s-visually-hidden">${esc(t("to"))}</span> ${esc(name(m.to))}<small>${esc(t(`mk_${m.kind}`))} · ${esc(t("byDate", { d: A.end(m.year) }))} · ${esc(t("each", { x: A.E(costOf(m)) }))}</small></span><button type="button" class="s-btn is-small" data-add="${k}" aria-label="${esc(t("add"))}: ${esc(name(m.from))} → ${esc(name(m.to))}">${esc(t("add"))}</button></li>`).join("")}</ul>
      ${ideas.length > 1 ? `<div class="s-actions"><button type="button" class="s-btn" id="add-all">${esc(t("addAll", { n: A.n(ideas.reduce((a, m) => a + m.people, 0)) }))}</button></div>` : ""}` : `<p id="no-ideas">${esc(t(last.over >= 0.5 ? "idNone" : "idNoNeed"))}</p>`}</div>
    <div class="s-card"><h2>${esc(t("mvTitle"))}</h2>${say ? `<p class="s-sub" id="ef-say" role="status">${esc(say)}</p>` : `<p class="s-sub">${esc(t("mvNone"))}</p>`}
      ${sc.moves.length ? `<div class="s-table-wrap"><table class="s-table cards edit"><tr><th class="l">${esc(t("from"))}</th><th class="l">${esc(t("to"))}</th><th>${esc(t("by"))}</th><th>${esc(t("people"))}</th><th>${esc(t("cost"))}</th><th></th></tr>${sc.moves.map(row).join("")}<tr class="tot"><td class="l">${esc(t("total"))}</td><td></td><td></td><td data-l="${esc(t("people"))}">${A.n(x.movedAll)}</td><td data-l="${esc(t("cost"))}">${A.E(x.moving)}</td><td></td></tr></table></div>` : ""}
      ${units.length > 1 ? `<div class="s-actions"><button type="button" class="s-btn" id="m-add">${esc(t("addMove"))}</button></div>` : ""}</div>
    ${rules.length ? `<div class="s-card"><h2>${esc(t("lawTitle"))}</h2><p class="s-sub">${esc(t("lawSub"))}</p><ul class="law">${rules.map(([c, text, url]) => `<li><b>${esc(c)}</b>${esc(text)}${url ? ` <a href="${url}" rel="noreferrer">${esc(t("source"))}</a>` : ""}</li>`).join("")}</ul></div>` : ""}
    <div class="run"><button type="button" class="s-btn is-primary" id="mo-go">${esc(t("moGo"))}</button></div>`;
  const add = ({ from, to, year, people }) => sc.moves.push({ from, to, year, people });
  document.querySelectorAll("[data-kind]").forEach((b) => b.addEventListener("change", () => { s.allow = KINDS.filter((k) => $(`k-${k}`).checked); A.redraw(); }));
  $("mo-accept").addEventListener("change", (e) => { s.accept = Math.min(100, Math.max(0, +e.target.value)) / 100; A.redraw(); });
  document.querySelectorAll("[data-add]").forEach((b) => b.addEventListener("click", () => { add(ideas[+b.dataset.add]); A.changed(); A.render(); $(`m-people-${sc.moves.length - 1}`).focus({ preventScroll: true }); }));
  $("add-all")?.addEventListener("click", () => { ideas.forEach(add); A.changed(); A.render(); $("m-people-0").focus({ preventScroll: true }); });
  $("m-add")?.addEventListener("click", () => { const a = over[0]?.[0] ?? units[0], b = units.find((u) => u !== a); add({ from: key(a), to: key(b), year: 1, people: 1 }); A.changed(); A.render(); $(`m-from-${sc.moves.length - 1}`).focus(); });
  document.querySelectorAll("#view-moves tr[data-k]").forEach((tr) => {
    const m = sc.moves[+tr.dataset.k];
    tr.addEventListener("change", (e) => { const f = e.target.dataset.f, v = e.target.value; if (f === "from" || f === "to") m[f] = JSON.parse(v); else if (+v >= 1) m[f] = Math.round(+v); A.redraw(); });
    tr.querySelector("[data-del]").addEventListener("click", () => { sc.moves.splice(+tr.dataset.k, 1); A.changed(); A.render(); ($(`m-from-${Math.min(+tr.dataset.k, sc.moves.length - 1)}`) ?? $("m-add")).focus(); });
  });
  $("mo-go").addEventListener("click", () => A.go("plan"));
}
