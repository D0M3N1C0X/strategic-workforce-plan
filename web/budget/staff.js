// From the rows of a staff file to people the budget can price, and everything wrong with the file in one pass: what
// stops the budget and what only deserves a look. Pure functions: no page, no network, no text (the page translates
// each code).
//
//   readStaff(file, mapping, how) -> { people, issues: [{ code, level: "stop" | "look", count, rows, detail }], bad }
//   how: { country, multiplier, paid, eurPln (0: pay is in euro), flat: { country: rate }, exclude }
const plain = (s) => String(s ?? "").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[łŁ]/g, "l").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
const median = (xs) => { const s = [...xs].sort((a, b) => a - b), k = s.length >> 1; return s.length ? (s.length % 2 ? s[k] : (s[k - 1] + s[k]) / 2) : NaN; };

const COUNTRY = { it: "IT", ita: "IT", italy: "IT", italia: "IT", pl: "PL", pol: "PL", poland: "PL", polska: "PL", polonia: "PL",
  de: "DE", deu: "DE", germany: "DE", deutschland: "DE", germania: "DE", es: "ES", esp: "ES", spain: "ES", espana: "ES", spagna: "ES" };
export const countryOf = (v) => { const p = plain(v); return COUNTRY[p] || String(v ?? "").trim(); };

export function number(v, decimalComma) {
  if (typeof v === "number") return v;
  let t = String(v ?? "").replace(/[\s'’€$£%]|zł|PLN|EUR/gi, "").replace(/^−/, "-");
  if (t === "") return NaN;
  if (decimalComma) t = t.replace(/\./g, "").replace(",", ".");
  else if (/^-?\d{1,3}(,\d{3})+(\.\d+)?$/.test(t)) t = t.replace(/,/g, "");
  return /^-?\d+(\.\d+)?$/.test(t) ? Number(t) : NaN;
}

// Dates: 2027-03-31, 31/03/2027, 31.3.27. Which part is the day is read from the whole column; when no date tells,
// the day comes first, as in Europe.
export function dateReader(values) {
  const parts = values.map((v) => String(v ?? "").trim().match(/^(\d{1,2})[/.-](\d{1,2})[/.-](\d{4}|\d{2})\b/)).filter(Boolean);
  const monthFirst = parts.some((p) => +p[2] > 12) && !parts.some((p) => +p[1] > 12);
  return (v) => {
    const s = String(v ?? "").trim();
    if (!s) return null;
    let y, m, d;
    const iso = s.match(/^(\d{4})-(\d{1,2})-(\d{1,2})/), eu = s.match(/^(\d{1,2})[/.-](\d{1,2})[/.-](\d{4}|\d{2})\b/);
    if (iso) [y, m, d] = [+iso[1], +iso[2], +iso[3]];
    else if (eu) { y = +eu[3] < 100 ? 2000 + +eu[3] : +eu[3]; [d, m] = monthFirst ? [+eu[2], +eu[1]] : [+eu[1], +eu[2]]; }
    else return undefined;
    const t = new Date(Date.UTC(y, m - 1, d));
    if (t.getUTCMonth() !== m - 1 || t.getUTCDate() !== d) return undefined;
    return y >= 2090 ? null : t.toISOString().slice(0, 10);      // 31/12/9999 is how software writes "no end"
  };
}

// Columns that name a person: the budget does not need them.
const PERSONAL = /^(first |last |full |employee |worker )?name$|^(nome|cognome|nominativo|nome cognome|cognome nome|dipendente|surname|family name|nachname|vorname|apellidos?|nombre|imie|nazwisko)$|codice fiscale|^cf$|tax (code|id)|social security|\bpesel\b|\bnif\b|\bdni\b|e ?mail|\biban\b|phone|telefono|cellulare|date of birth|birth ?date|data di nascita|indirizzo/;

export function readStaff(file, mapping, how) {
  const found = new Map(), dc = file.decimalComma, people = [], bad = new Set(), ids = new Set(), pays = [];
  const add = (code, level, line, detail) => {
    const k = `${code}|${detail ?? ""}`;
    if (!found.has(k)) found.set(k, { code, level, count: 0, rows: [], detail });
    const x = found.get(k);
    x.count++;
    if (line) x.rows.push(line);
    if (level === "stop" && line) bad.add(line);
  };
  for (const h of file.headers) if (PERSONAL.test(plain(h))) add("personal", "look", null, h);
  const column = (k) => (mapping[k] ? file.rows.map((r) => r[mapping[k]]) : []);
  const from = dateReader(column("hire_date")), to = dateReader(column("contract_end"));
  const flatMissing = new Set();
  file.rows.forEach((row, i) => {
    const line = file.lines?.[i] ?? i + 2, get = (k) => (mapping[k] ? row[mapping[k]] : "");
    if (how.exclude?.has(line)) return;
    const amount = (k) => { const raw = get(k); if (raw === "" || raw === null || raw === undefined) return 0; const n = number(raw, dc); if (Number.isNaN(n)) add("notNumber", "stop", line, mapping[k]); return n; };
    const id = String(get("employee_id") ?? "").trim() || `#${line}`;
    if (ids.has(id)) add("doubleId", "stop", line);
    ids.add(id);
    const country = mapping.country ? countryOf(get("country")) : how.country;
    if (!country) add("noCountry", "stop", line);
    else if (!["IT", "PL", "DE", "ES"].includes(country) && !(how.flat[country] >= 0)) flatMissing.add(country);
    let fte = mapping.fte ? number(get("fte"), dc) : 1;
    if (fte > 1.5) fte /= 100;                                                  // written as a percentage
    if (Number.isNaN(fte) || fte < 0) { add("badFte", "stop", line); fte = NaN; } else if (fte === 0) { add("zeroFte", "look", line); return; } else if (fte > 1) add("overFte", "look", line);
    const raw = get("base_salary"), rate = country === "PL" && how.eurPln ? how.eurPln : 1;
    let base = number(raw, dc);
    if (Number.isNaN(base)) { add(String(raw ?? "").trim() ? "notNumber" : "noPay", "stop", line, String(raw ?? "").trim() ? mapping.base_salary : undefined); }
    else if (base <= 0) { add("noPay", "stop", line); base = NaN; }
    base = (base * how.multiplier) / rate / (how.paid ? fte : 1);
    const bonus = amount("bonus") / rate, other = amount("other_costs") / rate;
    if (bonus < 0 || other < 0) add("negative", "look", line);
    const start = from(get("hire_date")), end = to(get("contract_end"));
    if (start === undefined || end === undefined) add("badDate", "stop", line, start === undefined ? mapping.hire_date : mapping.contract_end);
    if (start && end && end < start) add("endBeforeStart", "stop", line);
    const department = String(get("department") ?? "").trim() || "—";
    if (department === "—") add("noDepartment", "look", line);
    if (base > 0) pays.push([base, line, `${country}|${department}`]);
    if (!bad.has(line)) people.push({ id, line, country, department, role: String(get("role") ?? "").trim(), level: String(get("level") ?? "").trim(), fte, base, bonus, other, start: start ?? null, end: end ?? null });
  });
  for (const c of flatMissing) add("flatMissing", "stop", null, c);
  if (pays.length && median(pays.map(([b]) => b)) < 6000) add("payLooksMonthly", "look", null);
  if (pays.length && median(pays.map(([b]) => b)) > 250000) add("payLooksHigh", "look", null);
  const groups = Map.groupBy ? Map.groupBy(pays, (p) => p[2]) : pays.reduce((m, p) => m.set(p[2], [...(m.get(p[2]) || []), p]), new Map());
  for (const list of groups.values()) {
    if (list.length < 5) continue;
    const mid = median(list.map(([b]) => b));
    for (const [b, line] of list) if (b > mid * 6 || b < mid / 6) add("outlier", "look", line);
  }
  if (!people.length && !found.size) add("empty", "stop", null);
  return { people: flatMissing.size ? people.filter((p) => !flatMissing.has(p.country)) : people, bad: [...bad],
    issues: [...found.values()].sort((a, b) => (a.level === b.level ? b.count - a.count : a.level === "stop" ? -1 : 1)) };
}

// Actual cost by month and department: rows of { month, department, cost }. Months outside the year are left out and
// counted; the same month and department on several lines are added up.
export function readActuals(file, mapping, monthIndex) {
  const out = {}, day = dateReader(file.rows.map((r) => r[mapping.month]));
  let outside = 0;
  const wrong = [];
  file.rows.forEach((r, i) => {
    const raw = String(r[mapping.month] ?? "").trim(), line = file.lines?.[i] ?? i + 2, cost = number(r[mapping.cost], file.decimalComma);
    const a = raw.match(/^(\d{4})[-/.](\d{1,2})$/), b = raw.match(/^(\d{1,2})[-/.](\d{4})$/);
    let y, m;
    if (a) [y, m] = [+a[1], +a[2]];
    else if (b) [y, m] = [+b[2], +b[1]];
    else { const iso = day(raw); if (iso) [y, m] = iso.split("-").map(Number); }
    if (!(m >= 1 && m <= 12) || Number.isNaN(cost)) { wrong.push(line); return; }
    const k = monthIndex(y, m);
    if (!k) { outside++; return; }
    const d = String(r[mapping.department] ?? "").trim() || "—";
    out[d] ||= Array(12).fill(null);
    out[d][k - 1] = (out[d][k - 1] ?? 0) + cost;
  });
  return { values: out, outside, wrong };
}
