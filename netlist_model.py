"""Independent netlist generator for the zakat obligation check.

The web page model (zakat_model.py) evaluates gates on the fly.  This script builds
the same network as an explicit gate list, so that gate count, arrival times
(unit delay) and the two-input expansion can be computed by inspection.  It is a
second implementation used to cross-check the page model; it is not used by the page.
"""
import math
from collections import Counter

def build(m):
    assert m % 4 == 0
    s = m // 4
    g = []
    def add(t, out, ins):
        g.append((t, out, ins)); return out
    c = ["const1"]
    for i in range(m):                                   # stage 1: subtractor
        nd = add("NOT", f"nd{i}", [f"d{i}"])
        p = add("XOR", f"p{i}", [f"a{i}", nd])
        add("XOR", f"w{i}", [p, c[i]])
        u = add("AND", f"u{i}", [f"a{i}", nd])
        v = add("AND", f"v{i}", [p, c[i]])
        c.append(add("OR", f"c{i+1}", [u, v]))
    for j in range(m):                                   # stage 2a: bit cells
        add("XNOR", f"e{j}", [f"w{j}", f"n{j}"])
        add("NOT", f"nn{j}", [f"n{j}"])
        add("AND", f"g{j}", [f"w{j}", f"nn{j}"])
    for k in range(s):                                   # stage 2b: 4-bit slices
        b = 4 * k
        e = [f"e{b+3}", f"e{b+2}", f"e{b+1}", f"e{b}"]
        gg = [f"g{b+3}", f"g{b+2}", f"g{b+1}", f"g{b}"]
        add("AND", f"EQ{k}", e)
        t2 = add("AND", f"t2_{k}", [e[0], gg[1]])
        t3 = add("AND", f"t3_{k}", [e[0], e[1], gg[2]])
        t4 = add("AND", f"t4_{k}", [e[0], e[1], e[2], gg[3]])
        add("OR", f"GT{k}", [gg[0], t2, t3, t4])
    terms = [f"GT{s-1}"]                                 # stage 2c: G over the slices
    for k in range(s - 2, -1, -1):
        eqs = [f"EQ{x}" for x in range(s - 1, k, -1)]
        terms.append(add("AND", f"q{s-k}", eqs + [f"GT{k}"]))
    terms.append(add("AND", f"q{s+1}", [f"EQ{x}" for x in range(s - 1, -1, -1)]))
    add("OR", "G", terms)
    add("AND", "WAJIB", [f"c{m}", "G", "haul"])          # stage 3
    return g

FN = {"NOT": lambda v: 1 - v[0], "AND": lambda v: int(all(v)), "OR": lambda v: int(any(v)),
      "XOR": lambda v: v[0] ^ v[1], "XNOR": lambda v: 1 - (v[0] ^ v[1])}

def simulate(A, D, N, haul, m):
    v = {"const1": 1, "haul": haul}
    for i in range(m):
        v[f"a{i}"], v[f"d{i}"], v[f"n{i}"] = (A >> i) & 1, (D >> i) & 1, (N >> i) & 1
    for t, out, ins in build(m):
        v[out] = FN[t]([v[x] for x in ins])
    v["W"] = sum(v[f"w{i}"] << i for i in range(m))
    return v

def stats(m):
    """Gate count, unit-delay arrival times, two-input-equivalent count and depth."""
    net = build(m)
    cnt = Counter(t for t, _, _ in net)
    arr = {"const1": 0, "haul": 0}
    deep = {"const1": 0, "haul": 0}
    for i in range(m):
        for p in "adn":
            arr[f"{p}{i}"] = 0; deep[f"{p}{i}"] = 0
    two = 0
    for t, out, ins in net:
        arr[out] = 1 + max(arr[x] for x in ins)
        k = len(ins)
        two += 1 if k <= 2 else k - 1
        deep[out] = max(deep[x] for x in ins) + (1 if k <= 2 else math.ceil(math.log2(k)))
    return dict(gates=sum(cnt.values()), by_type=dict(cnt),
                d_cout=arr[f"c{m}"], d_wlast=arr[f"w{m-1}"], d_g=arr["G"], d_wajib=arr["WAJIB"],
                two_input=two, two_input_depth=deep["WAJIB"])

if __name__ == "__main__":
    for m in (16, 32, 36, 64):
        print(m, stats(m))
