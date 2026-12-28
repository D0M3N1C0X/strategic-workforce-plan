import { expect, test } from "@playwright/test";
import { readFile } from "node:fs/promises";
import { readXlsx, writeXlsx } from "../../web/design/xlsx.js";
import { parseCsv } from "../../web/design/table.js";
import { workfile } from "../../web/design/workfile.js";

const csv = (text, name = "staff.csv") => ({ name, mimeType: "text/csv", buffer: Buffer.from(text, "latin1") });
// Ten people in Milan and ten in Bari, as Excel saves them in Italy; one leaver, one contract that ends in the first year.
const row = (id, sede, reparto, assunto, uscita = "", scadenza = "", nato = "15/05/1985") => `${id};${sede};${reparto};${assunto};${uscita};${scadenza};${nato};30.000,00`;
const HEAD = "Matricola;Sede;Reparto;Data assunzione;Data cessazione;Scadenza contratto;Data di nascita;RAL";
const TWO = [HEAD, ...Array.from({ length: 10 }, (_, i) => row(100 + i, "Milano", "Qualit\u00e0", "01/02/2019")), ...Array.from({ length: 10 }, (_, i) => row(200 + i, "Bari", "Qualit\u00e0", "01/02/2019")), row(300, "Bari", "Qualit\u00e0", "01/02/2019", "20/06/2026")].join("\r\n");
let errors;

test.beforeEach(async ({ page }) => {
  errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("request", (r) => { const u = new URL(r.url()); if (/^http/.test(u.protocol) && u.origin !== "http://127.0.0.1:4173") errors.push(`left the page: ${r.url()}`); if (r.method() !== "GET") errors.push(r.method()); });
});
test.afterEach(() => expect(errors).toEqual([]));

const VIEWS = ["data", "people", "needs", "moves", "plan", "scenarios", "documents"];
const open = async (page, lang = "en") => { await page.goto(`/index.html?lang=${lang}`); await expect(page.locator("#sample")).toBeEnabled(); };
const go = (page, view) => page.locator(`#line [data-v="${view}"]`).click();
const sample = async (page, lang) => { await open(page, lang); await page.locator("#sample").click(); await expect(page.locator("#say")).toBeVisible(); };
const load = async (page, text = TWO, lang = "en") => { await open(page, lang); await page.locator("#file-staff").setInputFiles(csv(text)); await expect(page.locator("#check")).toBeVisible(); };
const set = async (page, id, value) => { await page.locator(id).fill(String(value)); await page.locator(id).press("Tab"); };
const still = async (page) => { await go(page, "people"); await set(page, "#r-first", 0); await set(page, "#r-late", 0); };   // nobody resigns: the rest can be checked by hand
const totals = async (page) => (await page.locator("#use-total").innerText()).split(":")[1].split(/, (?=\d)/).map((x) => Number(x.replace(/\D/g, "")));   // needed, hires, moves
const save = async (page, button, password) => {
  await page.locator(button).click();
  await page.locator("#password").fill(password);
  await page.locator("#password-2").fill(password);
  const wait = page.waitForEvent("download");
  await page.locator("#dialog-ok").click();
  return readFile(await (await wait).path(), "utf8");
};
const unlock = async (page, raw, name, password) => {
  await page.locator("#file-work").setInputFiles({ name, mimeType: "application/json", buffer: Buffer.from(raw) });
  await page.locator("#password").fill(password);
  await page.locator("#dialog-ok").click();
};

test("the sample company goes through all seven sections in both languages", async ({ page }) => {
  for (const lang of ["en", "it"]) {
    await sample(page, lang);
    for (const v of VIEWS) {
      await go(page, v);
      if (v === "documents") await page.locator("#d-read").click();
      expect(await page.locator("main").innerText()).not.toMatch(/\{\w+\}|undefined|NaN|\[object/);
      expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(0);
    }
  }
});

test("an Italian Excel CSV is read: people, leaver, day of the list", async ({ page }) => {
  await load(page);
  await expect(page.locator("#check")).toContainText("20 people in the company, 1 leavers read");
  await expect(page.locator("#y-snapshot")).toHaveValue("2026-06-30");
  await page.locator("#go").click();
  await expect(page.locator("#rt-say")).toContainText("example of 10%");
});

test("with less motion asked for, the page goes to the columns at once", async ({ page }) => {
  await page.setViewportSize({ width: 1000, height: 400 });
  await open(page);
  await page.evaluate(() => { const real = Element.prototype.scrollIntoView; window.asked = []; Element.prototype.scrollIntoView = function (o) { window.asked.push(o?.behavior); return real.call(this, o); }; });
  await page.locator("#file-staff").setInputFiles(csv(TWO));
  await expect(page.locator("#check")).toBeAttached();
  expect(await page.evaluate(() => window.asked)).toContain("instant");
  expect(await page.evaluate(() => window.asked)).not.toContain("smooth");
});

test("needs, a contract that ends and a ceiling on hires give the figures of a hand calculation", async ({ page }) => {
  await load(page, `${TWO}\r\n${row(301, "Bari", "Vendite", "01/02/2019", "", "31/12/2026")}`);
  await still(page);
  await go(page, "needs");
  await page.locator("#d-kind-0").selectOption("heads");
  for (const [y, v] of [[1, 20], [2, 25], [3, 30]]) await set(page, `#d-v${y}-0`, v);
  expect(await totals(page)).toEqual([31, 11, 0]);     // ten more in Quality, one to replace the contract in Sales
  await go(page, "plan");
  await set(page, "#pl-max", 3);
  await expect(page.locator("#say")).toContainText("7 hires. 4 posts stay empty");      // 1, 3 and 3 hires against the 11 needed
});

test("a move between two sites saves the hires and the page says which rule applies", async ({ page }) => {
  await load(page);
  await still(page);
  await go(page, "needs");
  await page.locator("#d-site-0").selectOption("Milano");
  await page.locator("#d-kind-0").selectOption("heads");
  for (const y of [1, 2, 3]) await set(page, `#d-v${y}-0`, 4);
  await page.locator("#d-add").click();
  await page.locator("#d-site-1").selectOption("Bari");
  await page.locator("#d-kind-1").selectOption("heads");
  for (const y of [1, 2, 3]) await set(page, `#d-v${y}-1`, 16);
  expect(await totals(page)).toEqual([20, 6, 0]);
  await go(page, "moves");
  await expect(page.locator("#mo-say")).toContainText("6 people would be over the need");
  await expect(page.locator(".ideas li")).toHaveCount(1);
  await expect(page.locator(".ideas li b.n")).toHaveText("3");           // half of six would accept
  await page.locator('[data-add="0"]').click();
  expect(await totals(page)).toEqual([20, 3, 3]);
  await expect(page.locator("#no-ideas")).toBeVisible();                 // who refused is not asked again
  await expect(page.locator("#view-moves")).toContainText("art. 2103");
  await set(page, "#m-people-0", 50);
  await expect(page.locator("#view-moves")).toContainText("only 10 found");
});

test("wrong rows are named, and the plan goes on without them", async ({ page }) => {
  await load(page, `${TWO}\r\n${row(100, "Milano", "Vendite", "31/02/2020")}`);
  await expect(page.locator("#go")).toBeDisabled();
  await expect(page.locator("#check")).toContainText("Rows: 23");
  await expect(page.locator('#line [data-v="plan"]')).toBeDisabled();
  await page.locator("#exclude").click();
  await expect(page.locator("#go")).toBeEnabled();
  await expect(page.locator("#check")).toContainText("1 rows left out");
});

test("only the department is needed, and the page says what is missing without the rest", async ({ page }) => {
  await open(page);
  await page.locator("#file-staff").setInputFiles(csv("who,where\nA,Lab\nB,Lab\n"));
  await expect(page.locator(".s-map-row.is-missing")).toHaveCount(1);
  await page.locator("#m-department").selectOption("where");
  await expect(page.locator("#go")).toBeEnabled();
  await expect(page.locator("#data-steps")).toContainText("retirements are not counted");
  for (const v of VIEWS) { await go(page, v); expect(await page.locator("main").innerText()).not.toMatch(/undefined|NaN|Infinity/); }
  await expect(page.locator("#d-budget")).toBeDisabled();
});

test("a new site is added to the needs and hired for", async ({ page }) => {
  await load(page);
  await still(page);
  await go(page, "needs");
  await page.locator("#d-new").click();
  await page.locator("#nu-site").fill("Bari");
  await page.locator("#nu-department").fill("Qualit\u00e0");
  await page.locator('#nu [type="submit"]').click();
  await expect(page.locator("#nu-error")).toContainText("already in the plan");
  await page.locator("#nu-site").fill("Torino");
  await page.locator("#nu-heads").fill("9");
  await page.locator('#nu [type="submit"]').click();
  expect(await totals(page)).toEqual([29, 9, 0]);
  await expect(page.locator("#d-v1-1")).toHaveValue("3");
});

test("the working file opens again with its password and not with another", async ({ page }) => {
  await load(page);
  await page.locator("#company").fill("Prova Srl");
  await go(page, "needs");
  await set(page, "#d-v1-0", 25);
  const before = await totals(page), raw = await save(page, "#save", "a long password");
  expect(raw).not.toContain("Prova");
  expect(raw).not.toContain("Milano");
  page.on("dialog", (d) => d.accept());
  await page.reload();
  await expect(page.locator("#open")).toBeEnabled();
  await unlock(page, raw, "x.plan", "another password");
  await expect(page.locator("#dialog-error")).toContainText("Wrong password");
  await page.locator("#password").fill("a long password");
  await page.locator("#dialog-ok").click();
  await expect(page.locator("#say")).toBeVisible();
  await expect(page.locator("#company")).toHaveValue("Prova Srl");
  expect(await totals(page)).toEqual(before);
});

test("the first year goes to the People budget and its file comes back", async ({ page }) => {
  await sample(page);
  const hires = Number((await page.locator("tr", { hasText: /^Hires/ }).first().locator("td").nth(1).innerText()).replace(/\D/g, ""));
  await go(page, "documents");
  const raw = await save(page, "#d-budget", "a long password"), { state } = await workfile("people-budget").unlock(raw, "a long password");
  expect(state.file.rows).toHaveLength(3443);            // the leavers stay behind
  expect(state.scenarios[0].hires.reduce((s, h) => s + h.count, 0)).toBe(hires);
  expect(state.scenarios[0].hires.every((h) => h.base > 10000)).toBe(true);
  expect(state.settings.start).toEqual([2026, 7]);
  page.on("dialog", (d) => d.accept());
  await open(page);
  await unlock(page, raw, "x.budget", "a long password");
  await expect(page.locator("#check")).toContainText("3,443 people in the company, 0 leavers read");
  await expect(page.locator("#go")).toBeEnabled();
});

test("the documents agree with the page", async ({ page }) => {
  await sample(page);
  const [, hired] = await totals(page);
  await go(page, "documents");
  const get = async (id) => { const w = page.waitForEvent("download"); await page.locator(id).click(); return readFile(await (await w).path()); };
  const book = await readXlsx((await get("#d-excel")).buffer.slice(0));
  expect(book.length).toBe(6);
  const rows = parseCsv((await get("#d-csv")).toString("utf8")).rows;
  expect(Math.abs(rows.reduce((s, r) => s + Number(r.hires), 0) - hired)).toBeLessThan(5);     // one decimal a line
  expect((await get("#d-word")).subarray(0, 2).toString()).toBe("PK");
});

test("an Excel staff list with real dates is read, level by level when asked", async ({ page }) => {
  await open(page);
  const bytes = writeXlsx([{ name: "Staff", rows: [["Site", "Country", "Department", "Grade", "Birth date"], ["Berlin", "Germany", "Tech", "Senior", "1961-01-15"], ["Berlin", "Germany", "Tech", "Junior", "1995-01-15"]] }]);
  await page.locator("#file-staff").setInputFiles({ name: "staff.xlsx", mimeType: "application/octet-stream", buffer: Buffer.from(bytes) });
  await expect(page.locator("#check")).toContainText("2 people in the company");
  await page.locator("#y-split").selectOption("level");
  await go(page, "needs");
  await expect(page.locator("#d-split-0")).toContainText("Senior");
  await go(page, "people");
  await expect(page.locator("#view-people .s-kpi").nth(2)).toContainText("1");
});

test("scenarios are copies that do not touch each other", async ({ page }) => {
  await load(page);
  await still(page);
  await go(page, "scenarios");
  await page.locator("#sc-copy").click();
  await go(page, "needs");
  await set(page, "#d-v1-0", 50);
  expect((await totals(page))[1]).toBe(10);
  await page.locator("#use-scenario").selectOption("0");
  expect((await totals(page))[1]).toBe(0);
});

test("nothing typed in the page or the file runs as code", async ({ page }) => {
  await load(page, 'Sede;Reparto;RAL\r\n<img src=x onerror=alert(1)>;<img src=x onerror=alert(1)>;30.000,00\r\nB;"a""b";30.000,00\r\n');
  await go(page, "scenarios");
  await page.locator("#sc-0").fill('<b id="bad">x</b>');
  await page.locator("#sc-0").press("Tab");
  for (const v of VIEWS) { await go(page, v); if (v === "documents") await page.locator("#d-read").click(); expect(await page.locator("main img, #bad").count()).toBe(0); }
});

test("the report's own scenarios still work", async ({ page }) => {
  await page.goto("/velatura/");
  await expect(page.locator(".s-kpi").first()).toBeVisible();
});

test("on a phone no section scrolls sideways", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 740 });
  await sample(page, "it");
  for (const v of VIEWS) { await go(page, v); expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth), v).toBeLessThanOrEqual(0); }
});
