import { createI18n } from "../design/i18n.js";
import { run, byField, LEVERS } from "./engine.js";

const T = {
  en: { brand: "Strategic workforce plan", eyebrow: "Workforce planning · FY2027-FY2029", title: "Who stays, who to hire, what it costs",
    lead: "A four-country employer of 3,443 people over three years. Move the levers and the plan follows: today's staff still here, the headcount the business needs, the hires that close the gap and their cost.",
    leversTitle: "Your scenario", exit: "Exit rates", exitHint: "Times FY2026's rate, the same for everyone; new joiners leave more.",
    growth: "Business growth after FY2027", growthHint: "Times the drivers' volume growth: Tech +8% a year, Sales +4%, Customer Service +3%.",
    automation: "Customer Service automation", automationHint: "Work taken off the first two levels each year.",
    months: "Time to hire", monthsHint: "Times the months each market takes, an assumption scaled from Eurostat vacancy rates: 4.7 months in Munich's customer service, 1 in Spain.",
    premium: "Contractor cost", premiumHint: "Times the loaded cost, while a vacancy is open.", resultTitle: "The plan",
    lDemand: "Demand", lHead: "Headcount after hiring", lSupply: "Today's staff still here", byDept: "Hires in three years, by department",
    note: "Expected values, the same arithmetic as the Excel model and the Python engine, checked against both. The report's simulations add the variation: about 60 more hires in FY2027, because a team with people to spare cannot lend them to one that is short.",
    report: "Report", code: "Code", synthetic: "Synthetic data. Not advice.",
    pBase: "Base", pAttr: "High attrition", pGrowth: "Fast growth", pAuto: "No automation", pTight: "Tight market",
    frase: "To meet demand of {d} people in June 2029 the employer hires about {h} in three years; {s} of today's staff are still there. Closing the gap costs {c} in recruiting and contractors.",
    kStay: "Today's staff in June 2029", kHires: "Hires in three years", kGap: "Recruiting and contractors", kPeople: "People cost, FY2029",
    year: "Year to 30 June", supply: "Still here", demand: "Demand", hires: "Hires", head: "Headcount", over: "Over demand", cost: "People cost",
    dept: "Department", today: "Today", total: "Total", x: "×{v}", pct: "{v} a year" },
  it: { brand: "Piano strategico del personale", eyebrow: "Pianificazione del personale · FY2027-FY2029", title: "Chi resta, chi assumere, quanto costa",
    lead: "Un datore di lavoro di 3.443 persone in quattro paesi, su tre anni. Muovi le leve e il piano segue: chi di oggi resta, l'organico che serve, le assunzioni che chiudono la differenza e il loro costo.",
    leversTitle: "Il tuo scenario", exit: "Uscite", exitHint: "Volte il tasso del FY2026, uguale per tutti; i nuovi assunti escono di più.",
    growth: "Crescita dopo il FY2027", growthHint: "Volte la crescita dei volumi: Tech +8% l'anno, Sales +4%, Customer Service +3%.",
    automation: "Automazione del Customer Service", automationHint: "Lavoro tolto ogni anno ai primi due livelli.",
    months: "Tempo per assumere", monthsHint: "Volte i mesi di ogni mercato, un'ipotesi scalata dai tassi di posti vacanti Eurostat: 4,7 mesi nel customer service di Monaco, 1 in Spagna.",
    premium: "Costo dei consulenti", premiumHint: "Volte il costo pieno, finché il posto è scoperto.", resultTitle: "Il piano",
    lDemand: "Fabbisogno", lHead: "Organico dopo le assunzioni", lSupply: "Personale di oggi ancora presente", byDept: "Assunzioni in tre anni, per reparto",
    note: "Valori attesi, gli stessi conti del modello Excel e del motore Python, verificati con entrambi. Le simulazioni del rapporto aggiungono la variabilità: circa 60 assunzioni in più nel FY2027, perché un team con persone in più non può prestarle a uno che ne ha meno.",
    report: "Rapporto (inglese)", code: "Codice", synthetic: "Dati sintetici. Non è consulenza.",
    pBase: "Base", pAttr: "Più uscite", pGrowth: "Crescita forte", pAuto: "Senza automazione", pTight: "Mercato teso",
    frase: "Per coprire un fabbisogno di {d} persone a giugno 2029 servono circa {h} assunzioni in tre anni; del personale di oggi ne restano {s}. Chiudere la differenza costa {c} tra selezione e consulenti.",
    kStay: "Personale di oggi a giugno 2029", kHires: "Assunzioni in tre anni", kGap: "Selezione e consulenti", kPeople: "Costo del personale, FY2029",
    year: "Anno al 30 giugno", supply: "Ancora presenti", demand: "Fabbisogno", hires: "Assunzioni", head: "Organico", over: "Oltre il fabbisogno", cost: "Costo del personale",
    dept: "Reparto", today: "Oggi", total: "Totale", x: "×{v}", pct: "{v} l'anno" },
};
const i18n = createI18n(T, "en");
const $ = (id) => document.getElementById(id);
const PRESETS = [["pBase", {}], ["pAttr", { exit_x: 1.3 }], ["pGrowth", { growth_x: 2 }], ["pAuto", { automation: 0 }],
  ["pTight", { hire_months_x: 1.5, premium: 1.6 }]];
const KEYS = ["exit_x", "growth_x", "automation", "hire_months_x", "premium"];
let inp, preset = "pBase";

const money = (v) => (Math.abs(v) >= 1e6 ? `€${i18n.number(v / 1e6, 1)}M` : `€${i18n.number(v / 1e3, 0)}k`);
function levers() { return Object.fromEntries(KEYS.map((k) => [k, Number($(k).value)])); }
function label(k, v) { return k === "automation" ? i18n.t("pct", { v: i18n.percent(v, 0) }) : i18n.t("x", { v: i18n.number(v, 2) }); }

function setLevers(lv) { KEYS.forEach((k) => { $(k).value = lv[k] ?? LEVERS[k]; }); }

function chart(r) {
  const W = 640, H = 260, L = 56, B = 30, top = 14, n = r.years.length;
  const vals = r.years.flatMap((y) => [y.demand, y.headcount, y.supply]);
  const lo = Math.floor(Math.min(...vals, inp.cells.reduce((s, c) => s + c.today, 0)) / 500) * 500;
  const hi = Math.ceil(Math.max(...vals) / 500) * 500;
  const x = (k) => L + (k + 0.5) * ((W - L - 10) / (n + 1));
  const y = (v) => top + (H - top - B) * (1 - (v - lo) / (hi - lo));
  const today = inp.cells.reduce((s, c) => s + c.today, 0);
  const series = [["demand", "--c-dem"], ["headcount", "--c-head"], ["supply", "--c-sup"]];
  let s = "";
  for (let v = lo; v <= hi; v += 500) s += `<line x1="${L}" x2="${W - 10}" y1="${y(v)}" y2="${y(v)}" stroke="currentColor" stroke-opacity=".12"/><text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${i18n.number(v)}</text>`;
  const labels = [i18n.t("today"), ...r.years.map((d) => d.year.replace("FY", ""))];
  labels.forEach((t, k) => { s += `<text x="${x(k)}" y="${H - 8}" text-anchor="middle">${t}</text>`; });
  for (const [key, color] of series) {
    const pts = [[x(0), y(today)], ...r.years.map((d, k) => [x(k + 1), y(d[key])])];
    s += `<polyline fill="none" stroke="var(${color})" stroke-width="3" points="${pts.map((p) => p.join(",")).join(" ")}"/>`;
    pts.forEach(([a, b]) => { s += `<circle cx="${a}" cy="${b}" r="4" fill="var(${color})"/>`; });
  }
  $("chart").innerHTML = `<title id="chart-t">${i18n.t("lDemand")}, ${i18n.t("lHead")}, ${i18n.t("lSupply")}</title>` + s;
}

function render() {
  const lv = levers();
  KEYS.forEach((k) => { $(`o-${k}`).textContent = label(k, lv[k]); });
  const r = run(inp, lv);
  const last = r.years[r.years.length - 1];
  const hires = r.years.reduce((s, y) => s + y.hires, 0);
  const gapCost = r.years.reduce((s, y) => s + y.hiring_cost + y.contractor_cost, 0);
  $("frase").textContent = i18n.t("frase", { d: i18n.number(last.demand), h: i18n.number(hires), s: i18n.number(last.supply), c: money(gapCost) });
  $("kpis").innerHTML = [["kStay", i18n.number(last.supply)], ["kHires", i18n.number(hires)], ["kGap", money(gapCost)],
    ["kPeople", money(last.people_cost)]].map(([k, v]) => `<div class="s-kpi"><div class="k">${i18n.t(k)}</div><div class="v">${v}</div></div>`).join("");
  chart(r);
  const head = ["year", "supply", "demand", "hires", "head", "over", "cost"];
  $("tab-anni").innerHTML = `<thead><tr>${head.map((h, j) => `<th class="${j ? "" : "l"}">${i18n.t(h)}</th>`).join("")}</tr></thead><tbody>` +
    r.years.map((y) => `<tr><td class="l">${y.year.replace("FY", "")}</td><td>${i18n.number(y.supply)}</td><td>${i18n.number(y.demand)}</td><td>${i18n.number(y.hires)}</td><td>${i18n.number(y.headcount)}</td><td>${i18n.number(y.surplus)}</td><td>${money(y.people_cost)}</td></tr>`).join("") + "</tbody>";
  const depts = [...new Set(inp.cells.map((c) => c.department))];
  const todayBy = {}; inp.cells.forEach((c) => { todayBy[c.department] = (todayBy[c.department] || 0) + c.today; });
  const hBy = [0, 1, 2].map((k) => byField(inp, r, "hires", k, "department"));
  const dBy = byField(inp, r, "demand", 2, "department");
  let tot = [0, 0, 0];
  $("tab-dip").innerHTML = `<thead><tr><th class="l">${i18n.t("dept")}</th><th>${i18n.t("today")}</th><th>${i18n.t("demand")} 2029</th><th>${i18n.t("hires")}</th></tr></thead><tbody>` +
    depts.map((d) => { const h = hBy.reduce((s, x) => s + x[d], 0); tot = [tot[0] + todayBy[d], tot[1] + dBy[d], tot[2] + h];
      return `<tr><td class="l">${d}</td><td>${i18n.number(todayBy[d])}</td><td>${i18n.number(dBy[d])}</td><td>${i18n.number(h)}</td></tr>`; }).join("") +
    `<tr class="tot"><td class="l">${i18n.t("total")}</td><td>${i18n.number(tot[0])}</td><td>${i18n.number(tot[1])}</td><td>${i18n.number(tot[2])}</td></tr></tbody>`;
}

function presets() {
  $("preset").innerHTML = PRESETS.map(([k]) => `<button type="button" class="s-btn is-small" data-p="${k}" aria-pressed="${k === preset}">${i18n.t(k)}</button>`).join("");
  $("preset").querySelectorAll("button").forEach((b) => b.addEventListener("click", () => {
    preset = b.dataset.p; setLevers({ ...LEVERS, ...PRESETS.find(([k]) => k === preset)[1] }); presets(); render();
  }));
}

inp = await (await fetch("inputs.json")).json();
setLevers(LEVERS);
KEYS.forEach((k) => $(k).addEventListener("input", () => { preset = ""; presets(); render(); }));
document.querySelectorAll("[data-lang-switch] button").forEach((b) => b.addEventListener("click", () => i18n.set(b.dataset.lang)));
i18n.apply();
i18n.onChange(() => { presets(); render(); });
presets();
render();
