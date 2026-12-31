"""Full end-to-end enumeration at m = 8: every (A, D, N) in 0..255 with HAUL in {0, 1}
(33,554,432 combinations) compared with the plain rule.  Slow (about 15 minutes on two cores).
Usage: python3 exhaustive_m8_full.py [workers]"""
import json, sys, time
from multiprocessing import Pool
from zakat_model import zakat

def part(a_range):
    lo, hi = a_range
    n = bad = 0
    for A in range(lo, hi):
        for D in range(256):
            ok_borrow = A >= D
            for N in range(256):
                plain1 = int(ok_borrow and A - D >= N)
                for h in (0, 1):
                    r = json.loads(zakat(A, D, N, h, 8))
                    n += 1
                    if r["wajib"] != (plain1 if h else 0):
                        bad += 1
    return n, bad

if __name__ == "__main__":
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    t0 = time.time()
    step = 256 // (w * 8)
    ranges = [(i, i + step) for i in range(0, 256, step)]
    with Pool(w) as p:
        res = p.map(part, ranges)
    total = sum(r[0] for r in res); bad = sum(r[1] for r in res)
    out = dict(combinations=total, mismatches=bad, seconds=round(time.time() - t0, 1))
    print(json.dumps(out))
    open("results_exhaustive_m8_full.json", "w").write(json.dumps(out, indent=2))
