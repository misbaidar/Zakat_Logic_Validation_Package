"""Reproduces the validation numbers of the article (Table 2 and Section 3.4).
Usage: python3 run_validation.py      (about one minute)
Writes results_validation.json."""
import json, time, platform
from zakat_model import zakat
from cases import designed_cases, boundary_cases, random_cases

def plain(A, D, N, h): return int(A >= D and A - D >= N and h == 1)

def check(A, D, N, h, m, tally):
    try:
        r = json.loads(zakat(A, D, N, h, m))
    except Exception:
        tally["errors"] += 1; return None
    tally["cases"] += 1
    if r["wajib"] == plain(A, D, N, h): tally["matches"] += 1
    else: tally["mismatches"] += 1
    return r

def new(): return dict(cases=0, matches=0, mismatches=0, errors=0)

out = dict(python=platform.python_version())
t0 = time.time()

# 1. designed cases (m = 36) and boundary cases (four widths, HAUL 0 and 1)
t = new()
for _, A, D, N, h in designed_cases(): check(A, D, N, h, 36, t)
out["designed_m36"] = dict(t)
t = new()
for m in (16, 32, 36, 64):
    for A, D, N in boundary_cases(m):
        for h in (0, 1): check(A, D, N, h, m, t)
out["boundary"] = dict(t)

# 2. exhaustive end-to-end at m = 4 (A, D, N, HAUL) and structured end-to-end at m = 8
t = new()
for A in range(16):
    for D in range(16):
        for N in range(16):
            for h in (0, 1): check(A, D, N, h, 4, t)
out["end_to_end_m4_exhaustive"] = dict(t)
t = new()
for A in range(256):
    for D in range(256):
        for N in (0, 1, 127, 128, 254, 255):
            for h in (0, 1): check(A, D, N, h, 8, t)
out["end_to_end_m8_structured"] = dict(t)

# 3. seeded random tests (Table 2)
rows = []
for m, count in ((16, 5000), (32, 5000), (36, 20000), (64, 5000)):
    seed = 20261230 + m
    t = new(); t.update(m=m, seed=seed, d_gt_a=0, blocked_by_cout=0, blocked_not_blocked=0)
    for A, D, N, h in random_cases(m, count, seed):
        r = check(A, D, N, h, m, t)
        if r is None: continue
        if D > A:
            t["d_gt_a"] += 1
            if h == 1 and r["G"] == 1:           # comparator alone would say "pay"
                if r["cout"] == 0 and r["wajib"] == 0: t["blocked_by_cout"] += 1
                else: t["blocked_not_blocked"] += 1
    rows.append(t)
out["random"] = rows
out["random_total"] = dict(cases=sum(r["cases"] for r in rows), matches=sum(r["matches"] for r in rows),
                           mismatches=sum(r["mismatches"] for r in rows), errors=sum(r["errors"] for r in rows),
                           d_gt_a=sum(r["d_gt_a"] for r in rows), blocked_by_cout=sum(r["blocked_by_cout"] for r in rows))
out["seconds"] = round(time.time() - t0, 1)
json.dump(out, open("results_validation.json", "w"), indent=2)
print(json.dumps(out, indent=1))
