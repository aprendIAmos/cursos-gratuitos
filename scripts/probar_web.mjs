import { chromium } from "playwright";
import assert from "node:assert/strict";

const base = process.env.BASE_URL || "http://127.0.0.1:8000/";
const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
try {
  const errors = [];
  page.on("pageerror", e => errors.push(e.message));
  const response = await page.goto(base, { waitUntil: "networkidle", timeout: 30000 });
  assert.equal(response.status(), 200, "Página HTTP 200");
  await page.locator("#counter").getByText("921 cursos").waitFor({ timeout: 12000 });
  assert.equal(await page.locator(".course-card").count(), 12, "12 fichas iniciales");
  const images = page.locator(".course-card .card-cover img");
  assert((await images.count()) >= 10, "Fotos en al menos diez tarjetas iniciales");
  const loaded = await images.evaluateAll(list => list.filter(img => img.complete && img.naturalWidth > 0).length);
  assert(loaded >= 10, "Las fotos de las tarjetas cargan correctamente");
  console.log("FOTOGRAFÍAS OK:", loaded, "fotos iniciales cargadas");
  await page.locator("#search").fill("carpintero");
  const resultLabel = await page.locator("#counter").innerText();
  assert.match(resultLabel, /^[1-9]\d* cursos?$/, "Búsqueda devuelve resultados");
  const titles = await page.locator(".course-card h3").allTextContents();
  assert(titles.every(s => s.toLocaleLowerCase("es").includes("carpintero")), "Coincidencia en títulos");
  await page.locator("#reset").click();
  await page.locator("#counter").getByText("921 cursos").waitFor();
  await page.locator("#category").selectOption({ index: 1 });
  assert((await page.locator(".course-card").count()) > 0, "Filtro por temática");
  await page.locator("#reset").click();
  await page.locator("#more").click();
  assert.equal(await page.locator(".course-card").count(), 24, "Paginación progresiva");
  const href = await page.locator(".course-card a").first().getAttribute("href");
  assert(href.startsWith("https://"), "Enlace seguro al portal oficial");
  assert.equal(errors.length, 0, "Errores JavaScript: " + errors.join(", "));
  console.log("PRUEBA WEB OK: 921 cursos, búsqueda, reset, temática, paginación, enlaces, sin errores JS.");
  await page.setViewportSize({ width: 390, height: 844 });
  await page.screenshot({ path: "mobile-test.png", fullPage: true });
  assert.equal(await page.locator(".course-card").count(), 24);
  console.log("PRUEBA MÓVIL OK: render a 390px.");
} finally {
  await browser.close();
}
