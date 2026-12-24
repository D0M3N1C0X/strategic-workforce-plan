// The staff list kept on this device for the other HR tools: kept, found again after a reload, opened, deleted.
import { expect, test } from "@playwright/test";

const STAFF = "Matricola;Cognome e nome;Genere;Reparto;Livello;RAL;Note\r\n"
  + ["F", "M", "F", "M", "F", "M"].map((g, i) => `ZX${901 + i};Rossi ${i};${g};Vendite;C1;${30 + i}.000,00;turni`).join("\r\n");
const PASSWORD = "a long password";
const strip = (page) => page.locator("#shelf");
let errors;

test.beforeEach(async ({ page }) => {
  errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("request", (r) => { if (/^http/.test(r.url()) && !r.url().startsWith("http://127.0.0.1:4173/")) errors.push(`left the page: ${r.url()}`); if (r.method() !== "GET") errors.push(r.method()); });
  page.on("dialog", (d) => d.accept());
});
test.afterEach(() => expect(errors).toEqual([]));

const unlock = async (page, password) => { await page.locator("#shelf-pass").fill(password); await page.locator("#shelf-ok").click(); };
async function keep(page) {
  await page.goto("/index.html?lang=en");
  await expect(strip(page)).toHaveAttribute("data-state", "none");
  await page.locator("#file-staff").setInputFiles({ name: "staff.csv", mimeType: "text/csv", buffer: Buffer.from(STAFF, "latin1") });
  await expect(strip(page)).toHaveAttribute("data-state", "offer");
  await strip(page).locator("[data-shelf=keep]").click();
  await expect(page.locator(".shelf-cols .is-never")).toContainText("Cognome e nome");
  await page.locator("#shelf-pass-2").fill(PASSWORD);
  await unlock(page, PASSWORD);
  await expect(strip(page)).toHaveAttribute("data-state", "here");
}

test("a list kept here is found after a reload, opens with its password only, and can be deleted", async ({ page }) => {
  await keep(page);
  await page.reload();
  await expect(strip(page)).toHaveAttribute("data-state", "kept");
  await expect(strip(page)).toContainText("6 people");
  await strip(page).locator("[data-shelf=use]").click();
  await unlock(page, "not the password");
  await expect(page.locator("#shelf-error")).toContainText("does not open");
  await unlock(page, PASSWORD);
  await expect(strip(page)).toHaveAttribute("data-state", "here");
  await expect(page.locator("#view-data")).toContainText("staff.csv");
  await expect(page.locator("#check")).toContainText("6 people in the company");
  await strip(page).locator("[data-shelf=del]").click();
  await expect(strip(page)).toHaveAttribute("data-state", "offer");
  await page.reload();
  await expect(strip(page)).toHaveAttribute("data-state", "none");
});

test("what stays on the device is unreadable without the password, and holds no names", async ({ page }) => {
  await keep(page);
  const kept = await page.evaluate(async () => {
    const db = await new Promise((done) => { const a = indexedDB.open("staff-shelf", 1); a.onsuccess = () => done(a.result); });
    const x = await new Promise((done) => { const a = db.transaction("kept").objectStore("kept").get("list"); a.onsuccess = () => done(a.result); });
    const open = Object.entries(x).filter(([, v]) => !(v instanceof ArrayBuffer || ArrayBuffer.isView(v)));
    const bytes = Object.values(x).filter((v) => v instanceof ArrayBuffer || ArrayBuffer.isView(v)).map((v) => new TextDecoder("latin1").decode(v)).join("");
    return { open: JSON.stringify(open), bytes, storage: JSON.stringify([{ ...localStorage }, { ...sessionStorage }]) };
  });
  for (const word of ["ZX901", "Rossi", "Vendite", "30.000", PASSWORD]) for (const where of Object.values(kept)) expect(where).not.toContain(word);
});
