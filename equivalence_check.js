// Compares the JavaScript fallback with the Python model output stored in the JSON file.
const fs = require("fs");
const { jsModel } = require("./js_model.js");
const rows = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const fields = ["W", "cout", "G", "wajib", "gates", "d_cout", "d_g", "d_wajib", "slices", "plain"];
const bad = Object.fromEntries(fields.map(f => [f, 0]));
let errors = 0;
for (const r of rows) {
  let js;
  try { js = jsModel(BigInt(r.A), BigInt(r.D), BigInt(r.N), r.h, r.m); } catch (e) { errors++; continue; }
  for (const f of fields) if (JSON.stringify(js[f]) !== JSON.stringify(r.py[f])) bad[f]++;
}
console.log(JSON.stringify({ inputs: rows.length, fields: fields.length, mismatches_per_field: bad,
  total_mismatches: Object.values(bad).reduce((a, b) => a + b, 0), errors, node: process.version }, null, 1));
