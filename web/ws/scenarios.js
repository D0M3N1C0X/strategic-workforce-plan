// Section 6: up to four plans side by side.
import { lines } from "../charts.js";

export function render(A) {
  const { t, esc, $, S } = A, all = S.scenarios.map((s) => ({ s, x: A.calc(s) })), pay = A.hasPay();
  const row = (label, get, cls = "") => `<tr class="${cls}"><td class="l">${esc(label)}</td>${all.map((c, i) => `<td>${esc(get(c.x, i))}</td>`).join("")}</tr>`;
  $("view-scenarios").innerHTML = `<div class="s-card"><h2>${esc(t("scTitle"))}</h2><p class="s-sub">${esc(t("scSub"))}</p>
    <div class="scs">${all.map(({ s, x }, i) => `<div class="sc${i === S.current ? " is-on" : ""}"><i style="background:var(--s${i + 1})"></i><div class="s-field"><label for="sc-${i}">${esc(t("scName"))}</label><input id="sc-${i}" data-name="${i}" maxlength="40" value="${esc(s.name)}"></div>
      <p class="v">${esc(A.many("nHires", x.hired))}</p><div class="s-actions">${i === S.current ? `<span class="s-pill is-ok">${esc(t("scActive"))}</span>` : `<button type="button" class="s-btn is-small" data-use="${i}">${esc(t("scUse"))}</button>`}
      ${all.length > 1 ? `<button type="button" class="s-btn is-link" data-drop="${i}" aria-label="${esc(t("remove"))}: ${esc(s.name)}">${esc(t("remove"))}</button>` : ""}</div></div>`).join("")}</div>
    ${all.length < 4 ? `<div class="s-actions"><button type="button" class="s-btn" id="sc-copy">${esc(t("scCopy", { s: A.plan().name }))}</button></div>` : ""}</div>
    ${all.length > 1 ? `<div class="s-card"><h2>${esc(t("scChart"))}</h2>${lines({ labels: A.years().map((k) => A.end(k)), series: all.map(({ s, x }) => ({ name: s.name, values: x.years.map((y) => y.hires) })), fmt: A.n, title: t("scChart"), esc })}
      <div class="legend">${all.map(({ s }, i) => `<span><i class="ln is-${i}" style="color:var(--s${i + 1})"></i>${esc(s.name)}</span>`).join("")}</div></div>` : ""}
    <div class="s-card"><div class="s-table-wrap"><table class="s-table"><tr><th class="l"></th>${all.map(({ s }) => `<th>${esc(s.name)}</th>`).join("")}</tr>
      ${row(t("kpHires"), (x) => A.n(x.hired), "tot")}${row(t("kpMoves"), (x) => A.n(x.movedAll))}${row(t("kpHere"), (x) => A.n(x.last.here))}${row(t("kpNeed", { d: A.end(S.settings.horizon) }), (x) => A.n(x.last.need))}${row(t("y_head"), (x) => A.n(x.last.head))}${row(t("y_over"), (x) => A.n(x.last.over))}${row(t("y_short"), (x) => A.n(x.last.short))}
      ${row(t("y_recruiting"), (x) => A.E(x.recruiting))}${row(t("y_moving"), (x) => A.E(x.moving))}${S.settings.cover ? row(t("y_cover"), (x) => A.E(x.cover)) : ""}${pay ? row(t("scPayroll", { d: A.end(S.settings.horizon) }), (x) => A.E(x.last.payroll)) + row(t("scOver"), (x) => A.E(x.overCost)) : ""}
      ${row(t("plExit"), (_, i) => { const v = S.scenarios[i].exit_x; return v === 1 ? t("asToday") : t(v < 1 ? "lessBy" : "moreBy", { p: A.pct(Math.abs(v - 1), 0) }); })}${row(t("plMax"), (_, i) => (S.scenarios[i].max_hires ? A.n(S.scenarios[i].max_hires) : t("noLimit")))}</table></div></div>`;
  $("sc-copy")?.addEventListener("click", () => {
    let name = t("scCopyName", { s: A.plan().name }).slice(0, 40);
    for (let k = 2; S.scenarios.some((s) => s.name === name); k++) name = `${t("scCopyName", { s: A.plan().name }).slice(0, 36)} ${k}`;
    S.scenarios.push({ ...A.copy(A.plan()), name }); S.current = S.scenarios.length - 1; A.changed(); A.render(); $(`sc-${S.current}`).focus();
  });
  document.querySelectorAll("[data-use]").forEach((b) => b.addEventListener("click", () => { S.current = +b.dataset.use; A.changed(); A.render(); }));
  document.querySelectorAll("[data-drop]").forEach((b) => b.addEventListener("click", () => { const i = +b.dataset.drop; S.scenarios.splice(i, 1); if (S.current >= i && S.current) S.current--; A.changed(); A.render(); }));
  document.querySelectorAll("[data-name]").forEach((x) => x.addEventListener("change", () => { const i = +x.dataset.name; S.scenarios[i].name = x.value.trim() || `${t("scenario")} ${i + 1}`; A.changed(); A.render(); }));
}
