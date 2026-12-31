#!/usr/bin/env bash
# Runs every check reported in the article, in order. Needs Python 3 and Node.js.
# Typical run time: a few minutes. Results are written to results_*.json.
set -euo pipefail
cd "$(dirname "$0")"

echo "== 1. extract the model from the page (verbatim) =="
python3 extract_model.py

echo "== 2. unit tests (20) =="
python3 -m unittest -v test_zakat_model

echo "== 3. designed, boundary, exhaustive m=4, structured m=8, seeded random =="
python3 run_validation.py > /dev/null
python3 - <<'PY'
import json
r = json.load(open("results_validation.json"))
print("random total:", r["random_total"])
for k in ("designed_m36", "boundary", "end_to_end_m4_exhaustive", "end_to_end_m8_structured"):
    print(k, r[k])
PY

echo "== 4. Python model vs JavaScript fallback (needs Node.js) =="
python3 equivalence_test.py

echo "== 5. browser test (optional) =="
if [ -d node_modules/playwright ] && [ -d node_modules/pyodide ]; then
  node browser_test.js > results_browser.json && echo "written: results_browser.json"
else
  echo "skipped. To run it: npm install playwright pyodide@0.26.4 && npx playwright install chromium"
fi

echo "Optional and slow (not part of the reported tables): python3 exhaustive_m8_full.py 2"
