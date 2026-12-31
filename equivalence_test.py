"""Equivalence test: the Python model (page primary engine) and the JavaScript fallback
(jsModel) receive identical inputs; ten output fields are compared.  Needs Node.js.
Usage: python3 equivalence_test.py"""
import json, subprocess
from zakat_model import zakat
from cases import designed_cases, boundary_cases, random_cases

inputs = []
for A in range(16):                                  # m = 4, every (A, D, N, HAUL)
    for D in range(16):
        for N in range(16):
            for h in (0, 1): inputs.append((A, D, N, h, 4))
for _, A, D, N, h in designed_cases(): inputs.append((A, D, N, h, 36))
for m in (16, 32, 36, 64):
    for A, D, N in boundary_cases(m):
        for h in (0, 1): inputs.append((A, D, N, h, m))
for m in (16, 32, 36, 64):
    for A, D, N, h in random_cases(m, 500, 7000 + m): inputs.append((A, D, N, h, m))

records = [dict(A=str(A), D=str(D), N=str(N), h=h, m=m, py=json.loads(zakat(A, D, N, h, m)))
           for A, D, N, h, m in inputs]
json.dump(records, open("equivalence_data.json", "w"))
res = subprocess.run(["node", "equivalence_check.js", "equivalence_data.json"], capture_output=True, text=True, check=True)
print(res.stdout)
open("results_equivalence.json", "w").write(res.stdout)
