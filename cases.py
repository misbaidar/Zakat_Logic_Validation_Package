"""Shared case generators: designed cases, boundary cases and the seeded random sampler."""
import random

NISAB36 = 85 * 2_540_000   # Rp 215,900,000 (85 g x Rp 2,540,000 per g)

def designed_cases():
    N = NISAB36
    return [("Above nisab", 300_000_000, 40_000_000, N, 1), ("Below nisab", 200_000_000, 40_000_000, N, 1),
            ("Debt larger", 60_000_000, 90_000_000, N, 1), ("At the nisab", N, 0, N, 1),
            ("One rupiah below", N - 1, 0, N, 1), ("Debt to the nisab", 300_000_000, 84_100_000, N, 1),
            ("Debt, one below", 300_000_000, 84_100_001, N, 1), ("Haul not met", 300_000_000, 40_000_000, N, 0),
            ("Both zero", 0, 0, N, 1), ("Full scale", 2**36 - 1, 0, N, 1)]

def boundary_cases(m):
    """Eleven (A, D, N) boundary triples per width; each is run with HAUL = 0 and 1."""
    M = 1 << m
    N = (M // 3) | 1
    pairs = [(N, 0), (N - 1, 0), (N + 1, 0),            # W = N, N - 1, N + 1
             (0, 0), (M - 1, 0), (M - 1, M - 1),        # W = 0 and W = maximum
             (5, 5), (5, 6),                            # D = A and D = A + 1
             (N + 7, 7), (N + 6, 7), (N + 8, 7)]        # boundary reached through a debt deduction
    return [(A, D, N) for A, D in pairs]

def random_cases(m, count, seed):
    """Stratified sample: first half D <= A, second half D > A; N and HAUL uniform."""
    rng = random.Random(seed)
    M = 1 << m
    half = count // 2
    out = []
    for _ in range(half):
        A = rng.randrange(0, M); D = rng.randrange(0, A + 1)
        out.append((A, D, rng.randrange(0, M), rng.randrange(2)))
    for _ in range(count - half):
        A = rng.randrange(0, M - 1); D = rng.randrange(A + 1, M)
        out.append((A, D, rng.randrange(0, M), rng.randrange(2)))
    return out
