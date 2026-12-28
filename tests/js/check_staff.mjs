// A staff list as other software writes it: each column is read whole and on its own (web/design/values.js).
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { matchColumns, parseCsv } from "../../web/design/table.js";
import { FIELDS, guessSnapshot, readPeople } from "../../web/staff.js";

const json = (path) => JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const how = { country: "ES", multiplier: 1, paid: false, eurPln: 4.2, pln: false, snapshot: "2026-06-30", flat: {}, own: {}, ages: {}, rules: json("../../web/budget/tool.json").rules };
const read = (text, more = {}) => { const file = parseCsv(text, FIELDS), { mapping } = matchColumns(file.headers, FIELDS); return { file, mapping, ...readPeople(file, mapping, { ...how, ...more }) }; };

const spain = read("id;pais;departamento;fecha de alta;fecha de nacimiento;sexo;salario base;fte;bonus\n"
  + "1;España;Ventas;01/03/2019;12/05/62;M;45.000,50;0.8;1539.70\n2;Spain;Ventas;15 marzo 2020;1/2/1990;H;30.000;1.000;\n");
assert.deepEqual(spain.issues, [], "nothing to correct");
assert.deepEqual(spain.people.map((p) => [p.country, p.sex, p.birth, p.hire, p.base]), [["ES", "F", "1962-05-12", "2019-03-01", 45000.5], ["ES", "M", "1990-02-01", "2020-03-15", 30000]]);
assert.ok(spain.people[0].cost > 45000.5 * 0.8 + 1539.7 && spain.people[0].cost < 60000, "four days in five and a bonus of 1,539.70, plus contributions");

const usa = read("id,department,hire date,exit date\n1,Sales,03/14/2024,\n2,Sales,02/03/2024,04/30/2026\n");
assert.equal(guessSnapshot(usa.file, usa.mapping, "2026-12-28"), "2026-04-30", "the month first, as the column shows");
assert.deepEqual(read("id,department,hire date,salary\n1,Sales,31/02/2024,abc\n").issues.map((i) => i.code).sort(), ["badDate", "notNumber"]);
console.log("Staff lists written by other software: all checks passed");
