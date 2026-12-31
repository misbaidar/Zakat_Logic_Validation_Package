// Browser test of simulasi_zakat.html with Playwright (Chromium).
// Setup:  npm install playwright pyodide@0.26.4 && npx playwright install chromium
// Usage: node browser_test.js [path-to-local-pyodide-0.26.4-folder]
// Path A: Pyodide loads (here served from a local copy of the same npm release, because the
//         test machine could not reach the CDN).  Path B: CDN blocked, JavaScript fallback.
const { chromium } = require("playwright");
const path = require("path"), fs = require("fs");
const pyodideDir = process.argv[2] || path.join(__dirname, "node_modules", "pyodide");
const page_url = "file://" + path.join(__dirname, "simulasi_zakat.html");
const MIME = { ".js": "application/javascript", ".wasm": "application/wasm", ".json": "application/json", ".zip": "application/zip", ".map": "application/json" };
const N = 85 * 2540000;
const CASES = [[300000000,40000000,1],[200000000,40000000,1],[60000000,90000000,1],[N,0,1],[N-1,0,1],
  [300000000,84100000,1],[300000000,84100001,1],[300000000,40000000,0],[0,0,1],[68719476735,0,1]];
const plain = (A, D, n, h) => +(A >= D && A - D >= n && h === 1);

async function run(browser, mode) {
  const ctx = await browser.newContext(); const page = await ctx.newPage();
  const errors = []; page.on("pageerror", e => errors.push(String(e)));
  await page.route("https://cdn.jsdelivr.net/**", route => {
    if (mode === "fallback") return route.abort();
    const f = decodeURIComponent(new URL(route.request().url()).pathname.split("pyodide@0.26.4/")[1] || "pyodide.js");
    const p = path.join(pyodideDir, f);
    if (!fs.existsSync(p)) return route.abort();
    route.fulfill({ status: 200, contentType: MIME[path.extname(p)] || "application/octet-stream", body: fs.readFileSync(p) });
  });
  await page.goto(page_url);
  const want = mode === "pyodide" ? "Python (Pyodide)" : "JavaScript cadangan";
  await page.waitForFunction(w => document.getElementById("eng").textContent.includes(w), want, { timeout: 90000 });
  const engine = await page.textContent("#eng");
  let ok = 0, bad = [];
  for (let i = 0; i < CASES.length; i++) {
    await page.click(`#presets button[data-case="${i + 1}"]`);
    const verdict = await page.textContent("#verdict");
    const rows = await page.$$eval("#sig tr", t => t.map(r => r.innerText));
    const [A, D, h] = CASES[i];
    const expect = plain(A, D, N, h) ? "WAJIB zakat" : "TIDAK wajib zakat";
    const agree = rows[rows.length - 1].includes("sama");
    if (verdict === expect && agree) ok++; else bad.push([i + 1, verdict, expect, agree]);
  }
  // custom inputs through the form, including a range error and invalid text
  await page.selectOption("#m", "16");
  await page.fill("#A", "60.000"); await page.fill("#D", "1.000"); await page.fill("#N", "50.000"); await page.check("#H");
  await page.click("#go");
  const v16 = await page.textContent("#verdict");
  await page.fill("#A", "70.000"); await page.fill("#N", "100.000"); await page.click("#go");
  const err1 = await page.textContent("#err");
  await page.fill("#N", "-5"); await page.click("#go");
  const err2 = await page.textContent("#err");
  const result = { mode, engine, browser: browser.version(), presets_ok: ok, presets_bad: bad,
    m16_custom_verdict: v16, m16_custom_expected: "WAJIB zakat", range_error_shown: err1.includes("tidak muat"), invalid_text_error_shown: err2.includes("bilangan bulat"),
    page_errors: errors };
  await ctx.close(); return result;
}
(async () => {
  const browser = await chromium.launch();
  const out = [await run(browser, "pyodide"), await run(browser, "fallback")];
  console.log(JSON.stringify(out, null, 1));
  await browser.close();
})();
