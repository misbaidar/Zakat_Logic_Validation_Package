# Validation package: parameterized logic design for checking zakat obligation

This package reproduces the numbers reported in the article "A Parameterized Logic Design for Checking Zakat Obligation: Subtractor, Magnitude Comparator, and Test Cases" (Sections 2.10, 3.1 to 3.5; Tables 1 and 2).

The model is not re-implemented here. `extract_model.py` copies the Python model (constant `PY`) and the JavaScript fallback (`jsModel`) verbatim from `simulasi_zakat.html`, so every test runs the code that the web page runs.

## Contents

| File | Purpose |
|---|---|
| `simulasi_zakat.html` | The web simulator (Pyodide 0.26.4 from jsDelivr, JavaScript fallback). |
| `extract_model.py` | Writes `zakat_model.py` and `js_model.js` from the page. |
| `netlist_model.py` | Independent explicit gate list; confirms gate count, delays, and the two-input expansion. |
| `cases.py` | The ten designed cases, the 11 boundary triples per width, and the seeded stratified random generator. |
| `test_zakat_model.py` | 20 unit tests (subtractor, borrow flag, comparator and slices, final gate, wrap-around, formulas, trace of Section 3.2, exhaustive m = 4 and m = 8 for the components). |
| `run_validation.py` | Designed, boundary, end-to-end m = 4 (all 8,192), structured m = 8 (786,432), seeded random tests; writes `results_validation.json`. |
| `equivalence_test.py`, `equivalence_check.js` | Python model vs JavaScript fallback on 10,290 identical inputs, ten output fields; writes `results_equivalence.json`. |
| `browser_test.js` | Playwright test of the page in Chromium (Pyodide path and fallback path); writes `results_browser.json`. |
| `exhaustive_m8_full.py` | Optional: all 33,554,432 end-to-end combinations at m = 8 (slow: tens of minutes on two cores). Not part of the reported tables. |
| `results_*.json` | Output of the runs reported in the article. |

## Requirements and how to run

Python 3.10 or later (reported runs: CPython 3.13) and Node.js (reported runs: Node.js 22). No third-party Python packages are needed.

```
bash run_all.sh
```

The browser test is optional and needs `npm install playwright pyodide@0.26.4` and `npx playwright install chromium` in this folder. In the reported run the Pyodide files were served from the local npm copy of release 0.26.4 (the test machine could not reach the CDN), so that run checks the page with the same Pyodide release but not the CDN download itself. The browser used was Chromium 158 (Playwright). Firefox and Safari were not tested.

## Expected results

| Check | Result |
|---|---|
| Unit tests | 20 of 20 pass |
| Designed cases (m = 36) | 10 of 10 match the plain rule |
| Boundary cases (m = 16, 32, 36, 64; HAUL 0 and 1) | 88 of 88 |
| End-to-end, m = 4, all inputs | 8,192 of 8,192 |
| End-to-end, m = 8, every (A, D), N in {0, 1, 127, 128, 254, 255}, both HAUL | 786,432 of 786,432 |
| Seeded random (seed = 20261230 + m) | 35,000 of 35,000; 17,500 with D > A |
| Net-debt cases with HAUL = 1 where the comparator alone says "pay" (blocked by C_out) | m = 16: 953; m = 32: 956; m = 36: 3,705; m = 64: 924 (total 6,538) |
| Python model vs JavaScript fallback | 10,290 inputs, 10 fields, 0 mismatches |
| Browser (Chromium 158) | 10 of 10 presets, custom 16-bit input, range and format errors, on both paths |

The seeds are 20261246 (m = 16), 20261262 (m = 32), 20261266 (m = 36), and 20261294 (m = 64). The random sample is stratified: half of the cases have D <= A and half have D > A, with N and HAUL uniform. Because N is uniform over the bus range, the "blocked by C_out" counts depend on this sampling protocol and are not real-world frequencies.

## Notes

- The page label "Contoh dari Tabel 1 artikel" matches the table numbering of the article; it is the only difference from the page as first written (previously "Tabel 2").
- Gate counts and delays are theoretical (unit delay, multi-input gates counted as one). No synthesis or hardware measurement was done.
- Random and finite exhaustive tests are not a formal proof for all 36-bit inputs.

## License and citation

Code: MIT (see `LICENSE`). This is a default suggestion; the authors must confirm the license and the copyright holder before publishing. A Creative Commons license (for example CC BY 4.0) is a common choice for the text and the result files.

Citation: [AUTHORS: add repository URL or DOI here and in the article, Section 2.10].
