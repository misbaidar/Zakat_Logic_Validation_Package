"""Automated tests for the gate-level model extracted from simulasi_zakat.html.
Run:  python3 -m unittest -v test_zakat_model
Fast by default; the slower 8-bit exhaustive tests run in a few seconds."""
import json, random, unittest
from zakat_model import zakat
import netlist_model as nl

def run(A, D, N, h, m):
    return json.loads(zakat(A, D, N, h, m))

def plain(A, D, N, h):
    return int(A >= D and A - D >= N and h == 1)

class FullAdderAndSubtractor(unittest.TestCase):
    def test_subtractor_sum_exhaustive_m4(self):
        for A in range(16):
            for D in range(16):
                self.assertEqual(int(run(A, D, 0, 1, 4)["W"]), (A - D) % 16, (A, D))

    def test_subtractor_sum_exhaustive_m8(self):
        for A in range(256):
            for D in range(256):
                self.assertEqual(int(run(A, D, 0, 1, 8)["W"]), (A - D) % 256, (A, D))

    def test_borrow_flag_exhaustive_m4(self):
        for A in range(16):
            for D in range(16):
                self.assertEqual(run(A, D, 0, 1, 4)["cout"], int(A >= D), (A, D))

    def test_borrow_flag_exhaustive_m8(self):
        for A in range(256):
            for D in range(256):
                self.assertEqual(run(A, D, 0, 1, 8)["cout"], int(A >= D), (A, D))

    def test_zero_debt_returns_assets_and_no_borrow(self):
        # With D = 0 every nd_i = 1, so W = A + 1111 + 1 = A (mod 16) and C_out = 1.
        for A in range(16):
            r = run(A, 0, 0, 1, 4)
            self.assertEqual((int(r["W"]), r["cout"]), (A, 1))

    def test_carry_ripples_through_all_stages(self):
        # A = 1000...0, D = 0111...1 gives W = 1 and a carry that crosses every stage.
        for m in (16, 36, 64):
            A, D = 1 << (m - 1), (1 << (m - 1)) - 1
            r = run(A, D, 0, 1, m)
            self.assertEqual((int(r["W"]), r["cout"]), (1, 1))

class Comparator(unittest.TestCase):
    def test_comparator_exhaustive_m4(self):
        for A in range(16):
            for N in range(16):
                self.assertEqual(run(A, 0, N, 1, 4)["G"], int(A >= N), (A, N))

    def test_comparator_exhaustive_m8(self):
        for A in range(256):
            for N in range(256):
                self.assertEqual(run(A, 0, N, 1, 8)["G"], int(A >= N), (A, N))

    def test_slice_signals_m8(self):
        for A in range(256):
            for N in range(0, 256, 5):
                r = run(A, 0, N, 1, 8)
                for k in range(2):
                    w, n = (A >> 4 * k) & 15, (N >> 4 * k) & 15
                    self.assertEqual(r["slices"][k], [int(w == n), int(w > n)], (A, N, k))

class FinalGateAndWidth(unittest.TestCase):
    def test_final_and_gate_truth_table(self):
        # (cout, G) = (1,1), (1,0), (0,1), (0,0) at m = 4, then HAUL in {0, 1}
        cases = {(1, 1): (15, 0, 1), (1, 0): (3, 0, 9), (0, 1): (3, 9, 1), (0, 0): (3, 9, 15)}
        for (c, g), (A, D, N) in cases.items():
            for h in (0, 1):
                r = run(A, D, N, h, 4)
                self.assertEqual((r["cout"], r["G"]), (c, g))
                self.assertEqual(r["wajib"], c & g & h)

    def test_wraparound_case3_m36(self):
        r = run(60_000_000, 90_000_000, 215_900_000, 1, 36)
        self.assertEqual(int(r["W"]), 2**36 - 30_000_000)
        self.assertEqual((r["cout"], r["G"], r["wajib"]), (0, 1, 0))

    def test_designed_cases_m36(self):
        N = 85 * 2_540_000
        cases = [(300_000_000, 40_000_000, 1), (200_000_000, 40_000_000, 1), (60_000_000, 90_000_000, 1),
                 (N, 0, 1), (N - 1, 0, 1), (300_000_000, 84_100_000, 1), (300_000_000, 84_100_001, 1),
                 (300_000_000, 40_000_000, 0), (0, 0, 1), (2**36 - 1, 0, 1)]
        for A, D, h in cases:
            self.assertEqual(run(A, D, N, h, 36)["wajib"], plain(A, D, N, h), (A, D, h))

    def test_boundaries_all_widths(self):
        for m in (16, 32, 36, 64):
            M = 1 << m
            N = (M // 3) | 1
            for A, D in ((N, 0), (N - 1, 0), (N + 1, 0), (0, 0), (M - 1, 0), (M - 1, M - 1),
                         (5, 5), (5, 6), (N + 7, 7), (N + 6, 7), (N + 8, 7)):
                for h in (0, 1):
                    self.assertEqual(run(A, D, N, h, m)["wajib"], plain(A, D, N, h), (m, A, D, h))

    def test_values_above_range_are_truncated_not_wrapped_into_decision(self):
        # The page rejects such input before calling the model.  Called directly, the model
        # reads only the lowest m bits (bit(v, i) = (v >> i) & 1), as stated in the article.
        self.assertEqual(run(2**4 + 3, 0, 1, 1, 4)["W"], run(3, 0, 1, 1, 4)["W"])

class CostAndDelay(unittest.TestCase):
    def test_gate_count_formula(self):
        for m in (4, 8, 16, 32, 36, 64):
            self.assertEqual(run(1, 0, 1, 1, m)["gates"], 9 * m + 6 * (m // 4) + 2)

    def test_delay_formulas(self):
        for m in (4, 8, 16, 32, 36, 64):
            r = run(1, 0, 1, 1, m)
            self.assertEqual((r["d_cout"], r["d_g"], r["d_wajib"]), (2 * m + 2, 2 * m + 5, 2 * m + 6))

    def test_page_model_matches_independent_netlist(self):
        for m in (16, 32, 36, 64):
            st = nl.stats(m)
            r = run(1, 0, 1, 1, m)
            self.assertEqual((r["gates"], r["d_cout"], r["d_g"], r["d_wajib"]),
                             (st["gates"], st["d_cout"], st["d_g"], st["d_wajib"]))
            self.assertEqual(st["d_wlast"], 2 * m + 1)

    def test_netlist_and_page_model_agree_on_random_inputs(self):
        rng = random.Random(20261230)
        for m in (4, 16, 36):
            M = 1 << m
            for _ in range(300):
                A, D, N, h = rng.randrange(M), rng.randrange(M), rng.randrange(M), rng.randrange(2)
                r, v = run(A, D, N, h, m), nl.simulate(A, D, N, h, m)
                self.assertEqual((int(r["W"]), r["cout"], r["G"], r["wajib"]),
                                 (v["W"], v[f"c{m}"], v["G"], v["WAJIB"]))

class EndToEnd(unittest.TestCase):
    def test_end_to_end_exhaustive_m4(self):
        for A in range(16):
            for D in range(16):
                for N in range(16):
                    for h in (0, 1):
                        self.assertEqual(run(A, D, N, h, 4)["wajib"], plain(A, D, N, h), (A, D, N, h))

class WorkedTrace(unittest.TestCase):
    def test_worked_trace_m4_matches_article(self):
        # Section 3.2 of the article: m = 4, A = 13, D = 6, N = 9, HAUL = 1.
        v = nl.simulate(13, 6, 9, 1, 4)
        rows = [(v[f"a{i}"], v[f"nd{i}"], v[f"c{i}"] if i else 1, v[f"w{i}"], v[f"c{i+1}"]) for i in range(4)]
        self.assertEqual(rows, [(1, 1, 1, 1, 1), (0, 0, 1, 1, 0), (1, 0, 0, 1, 0), (1, 1, 0, 0, 1)])
        r = run(13, 6, 9, 1, 4)
        self.assertEqual((int(r["W"]), r["cout"], r["G"], r["wajib"], r["slices"]), (7, 1, 0, 0, [[0, 0]]))

if __name__ == "__main__":
    unittest.main(verbosity=2)
