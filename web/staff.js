// From the rows of a staff file to people the plan can follow, and everything wrong with the file in one pass: what
// stops the plan and what only deserves a look. Numbers, dates and countries are read by the People budget tool's own
// functions (budget/staff.js), so the two tools understand the same file in the same way. No page, no network, no text.
//
//   readPeople(file, mapping, how) -> { people, leavers, issues: [{ code, level, count, rows, detail }], bad }
//   people are in the company on the snapshot day (or join after it); leavers left on or before it
import { countryOf, dateReader, number } from "./budget/staff.js";
import { onCosts, rulesFor } from "./budget/plan.js";
import { addMonths, yearsBetween } from "./plan.js";

const plain = (s) => String(s ?? "").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[łŁ]/g, "l").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
const median = (xs) => { const s = [...xs].sort((a, b) => a - b), k = s.length >> 1; return s.length ? (s.length % 2 ? s[k] : (s[k - 1] + s[k]) / 2) : NaN; };
const WOMAN = /^(f|w|k|female|woman|femmina|donna|kobieta|weiblich|frau|mujer|femenino|femme)$/, MAN = /^(m|h|male|man|maschio|uomo|mezczyzna|mannlich|mann|herr|hombre|varon|masculino|homme)$/;
export const sexOf = (v) => { const p = plain(v); return WOMAN.test(p) ? "F" : MAN.test(p) ? "M" : ""; };

export const FIELDS = [
  ["department", true, ["reparto", "dipartimento", "centro di costo", "cost centre", "cost center", "cdc", "funzione", "area", "ufficio", "dzial", "abteilung", "departamento", "unit", "team"]],
  ["site", false, ["sede", "sede di lavoro", "location", "office", "work location", "city", "citta", "stabilimento", "plant", "filiale", "unita produttiva", "standort", "centro", "centro de trabajo", "lokalizacja", "miejsce pracy"]],
  ["country", false, ["paese", "nazione", "country code", "kraj", "land", "pais"]],
  ["role", false, ["mansione", "ruolo", "job title", "job", "position", "qualifica", "stanowisko", "puesto", "posizione"]],
  ["level", false, ["livello", "grade", "job level", "inquadramento", "categoria", "band"]],
  ["hire_date", false, ["data assunzione", "data di assunzione", "assunto il", "start date", "data zatrudnienia", "eintrittsdatum", "fecha de alta"]],
  ["exit_date", false, ["data cessazione", "data di cessazione", "cessato il", "data uscita", "termination date", "leaving date", "data dimissioni", "austrittsdatum", "fecha de baja", "data zwolnienia"]],
  ["contract_end", false, ["scadenza", "scadenza contratto", "data scadenza", "fine contratto", "contract end date", "end date", "data fine", "vertragsende", "fecha fin"]],
  ["birth_date", false, ["data di nascita", "data nascita", "date of birth", "dob", "birth date", "birth year", "year of birth", "anno di nascita", "geburtsdatum", "fecha de nacimiento", "data urodzenia"]],
  ["age", false, ["eta", "alter", "edad", "wiek"]],
  ["gender", false, ["sex", "sesso", "genere", "plec", "geschlecht", "sexo", "genero"]],
  ["employee_id", false, ["matricola", "id", "codice dipendente", "employee number", "personnel number", "worker id", "numero", "personalnummer", "id empleado", "nr ewidencyjny"]],
  ["fte", false, ["full time equivalent", "part time", "percentuale part time", "part time %", "% part time", "etat", "wymiar etatu", "arbeitszeitanteil", "jornada", "tempo pieno"]],
  ["base_salary", false, ["salary", "base", "base pay", "annual salary", "base salary eur", "annual base pay", "annual base pay eur", "ral", "retribuzione", "retribuzione base", "retribuzione annua", "retribuzione annua lorda", "retribuzione mensile", "stipendio", "stipendio base", "grundgehalt", "salario base", "wynagrodzenie", "wynagrodzenie zasadnicze"]],
  ["bonus", false, ["premio", "variable", "variable pay", "variabile", "bonus annuo", "premi", "mbo", "premia", "pramie"]],
].map(([key, required, aliases]) => ({ key, required, aliases }));

// Columns that name a person: the plan does not need them.
const PERSONAL = /^(first |last |full |employee |worker )?name$|^(nome|cognome|nominativo|nome cognome|cognome nome|dipendente|surname|family name|nachname|vorname|apellidos?|nombre|imie|nazwisko)$|codice fiscale|^cf$|tax (code|id)|social security|\bpesel\b|\bnif\b|\bdni\b|e ?mail|\biban\b|phone|telefono|cellulare|indirizzo/;

// The day the list seems to describe: the end of the month of the last hire or leaver in it, never after today.
export function guessSnapshot(file, mapping, today) {
  let last = "";
  for (const k of ["hire_date", "exit_date"]) {
    if (!mapping[k]) continue;
    const xs = file.rows.map((r) => r[mapping[k]]), read = dateReader(xs);
    for (const x of xs) { const d = read(x); if (d && d <= today && d > last) last = d; }
  }
  const [y, m] = (last || today).split("-").map(Number), end = new Date(Date.UTC(y, m, 0)).toISOString().slice(0, 10);
  return end <= today ? end : today;
}

export function readPeople(file, mapping, how) {
  const found = new Map(), dc = file.decimalComma, people = [], leavers = [], bad = new Set(), ids = new Set(), pays = [], snap = how.snapshot;
  const add = (code, level, line, detail) => {
    const k = `${code}|${detail ?? ""}`;
    if (!found.has(k)) found.set(k, { code, level, count: 0, rows: [], detail });
    const x = found.get(k);
    x.count++;
    if (line) x.rows.push(line);
    if (level === "stop" && line) bad.add(line);
  };
  for (const h of file.headers) if (PERSONAL.test(plain(h))) add("personal", "look", null, h);
  const reader = (k) => dateReader(mapping[k] ? file.rows.map((r) => r[mapping[k]]) : []);
  const dates = Object.fromEntries(["hire_date", "exit_date", "contract_end", "birth_date"].map((k) => [k, reader(k)]));
  const rules = rulesFor(how.rules, +addMonths(snap, 12).slice(0, 4), { ...how.own, FLAT: how.flat, EUR_PLN: how.eurPln });
  const known = new Set(["IT", "PL", "DE", "ES"]), flatMissing = new Set(), noAge = new Set();
  file.rows.forEach((row, i) => {
    const line = file.lines?.[i] ?? i + 2, get = (k) => (mapping[k] ? row[mapping[k]] : "");
    if (how.exclude?.has(line)) return;
    const text = (k) => String(get(k) ?? "").trim();
    const date = (k) => { const d = dates[k](get(k)); if (d === undefined) add("badDate", "stop", line, mapping[k]); return d || null; };
    const hire = date("hire_date"), exit = date("exit_date");
    let end = date("contract_end");
    if (hire && ((exit && exit < hire) || (end && end < hire))) add("endBeforeStart", "stop", line);
    const gone = Boolean(exit && exit <= snap), id = text("employee_id") || `#${line}`;
    if (!gone) { if (ids.has(id)) add("doubleId", "stop", line); ids.add(id); }
    if (!gone && end && end <= snap) { add("contractPast", "look", line); end = null; }
    if (hire && hire > snap) add("joinsLater", "look", line);
    const country = mapping.country ? countryOf(get("country")) : how.country;
    if (!country) add("noCountry", "stop", line);
    const department = text("department") || "—";
    if (department === "—" && !gone) add("noDepartment", "look", line);

    // age: a birth date, a year alone (taken at mid-year) or an age in whole years (taken half-way through)
    let birth = null;
    if (mapping.birth_date && text("birth_date")) {
      const year = text("birth_date").match(/^(19|20)\d\d$/);
      if (year) birth = `${year[0]}-07-01`;
      else { birth = dates.birth_date(get("birth_date")); if (birth === undefined) { add("badDate", "stop", line, mapping.birth_date); birth = null; } }
    } else if (mapping.age && text("age")) { const a = number(get("age"), dc); if (a >= 0) birth = addMonths(snap, -(Math.floor(a) * 12 + 6)); else add("notNumber", "stop", line, mapping.age); }
    if (birth) { const a = yearsBetween(birth, snap); if (a < 14 || a > 85) { if (!gone) add("oddAge", "look", line); birth = null; } } else if (!gone && (mapping.birth_date || mapping.age)) add("noBirth", "look", line);
    const sex = sexOf(get("gender"));
    if (!gone && birth && country === "PL" && !sex) add("noSex", "look", line);
    if (!gone && birth && country && !known.has(country) && !(how.ages[country] > 0)) noAge.add(country);

    // pay, only for people still here
    let cost = null, base = null, bonus = 0;
    if (!gone && mapping.base_salary) {
      let fte = mapping.fte && text("fte") !== "" ? number(get("fte"), dc) : 1;
      if (fte > 1.5) fte /= 100;
      if (Number.isNaN(fte) || fte < 0 || fte > 1.5) { add("badFte", "stop", line); fte = NaN; }
      const raw = text("base_salary"), rate = country === "PL" && how.pln ? how.eurPln : 1, n = number(get("base_salary"), dc);
      bonus = text("bonus") === "" ? 0 : number(get("bonus"), dc) / rate;
      if (Number.isNaN(bonus)) { add("notNumber", "stop", line, mapping.bonus); bonus = 0; }
      if (raw !== "" && Number.isNaN(n)) add("notNumber", "stop", line, mapping.base_salary);
      else if (!(n > 0) || fte === 0) add("noPay", "look", line);
      else {
        base = (n * how.multiplier) / rate / (how.paid ? fte : 1);
        pays.push(base);
        if (country && !known.has(country) && !(how.flat[country] >= 0)) flatMissing.add(country);
        else if (country && !Number.isNaN(fte)) { const paid = base * fte, gross = paid + bonus; cost = gross + onCosts(country, gross, paid, rules); }
      }
    }
    if (bad.has(line)) return;
    (gone ? leavers : people).push({ id, line, country, site: text("site") || country, department, split: how.split ? text(how.split) || "—" : "", hire, exit, contract_end: end, birth, sex, cost, base, bonus });
  });
  for (const c of flatMissing) add("flatMissing", "stop", null, c);
  for (const c of noAge) add("noPensionAge", "look", null, c);
  if (pays.length && median(pays) < 6000) add("payLooksMonthly", "look");
  if (pays.length && median(pays) > 250000) add("payLooksHigh", "look");
  if (!people.length && !bad.size) add("empty", "stop");
  const sites = new Map();
  for (const p of people) { if (sites.has(p.site) && sites.get(p.site) !== p.country) add("siteTwice", "look", p.line, p.site); else sites.set(p.site, p.country); }
  // leavers missing for part of the last year would make turnover look lower than it is
  const year = leavers.filter((p) => p.exit > addMonths(snap, -12)).map((p) => p.exit).sort();
  if (mapping.exit_date && people.length >= 50 && year.length >= 10) {
    if (year[0] > addMonths(snap, -9)) add("leaversStart", "look", null, year[0]);
    if (year.at(-1) < addMonths(snap, -3)) add("leaversStop", "look", null, year.at(-1));
  }
  return { people, leavers, bad: [...bad], issues: [...found.values()].sort((a, b) => (a.level === b.level ? b.count - a.count : a.level === "stop" ? -1 : 1)) };
}
