"""Independent check of the basis-partition generating function for small n.

Definition (Gupta; as stated in OEIS A066447): the successive ranks of a partition
pi = (pi_1 >= pi_2 >= ...) with Durfee square of side d are r_k = pi_k - pi'_k,
k = 1..d (pi' the conjugate).  pi is a basis partition if its size is the least among all
partitions with the same successive-rank vector (r_1, ..., r_d).

This script enumerates all partitions of size <= N, groups them by rank vector, counts
for each n the partitions of n that have minimal size in their group, and compares with
the coefficients of sum_r q^(r^2) prod_{k<=r} (1+q^k)/(1-q^k).  It also reports whether
the minimal partition is ever non-unique.
"""
import sys
from collections import defaultdict


def partitions(n, maxpart=None):
    if maxpart is None:
        maxpart = n
    if n == 0:
        yield ()
        return
    for k in range(min(n, maxpart), 0, -1):
        for rest in partitions(n - k, k):
            yield (k,) + rest


def rank_vector(p):
    conj = [sum(1 for x in p if x > j) for j in range(p[0])] if p else []
    d = sum(1 for i, x in enumerate(p) if x >= i + 1)
    return tuple(p[k] - conj[k] for k in range(d))


def gap_condition(p):
    """The characterisation proved in proof.md, Section 1: with Durfee side d,
    lam_k = p_k - d and mu_k = p'_k - d (k <= d), and gaps a_k = lam_k - lam_{k+1},
    b_k = mu_k - mu_{k+1} (lam_{d+1} = mu_{d+1} = 0), p is basic iff min(a_k, b_k) = 0 for all k."""
    if not p:
        return True
    d = sum(1 for i, x in enumerate(p) if x >= i + 1)
    conj = [sum(1 for x in p if x > j) for j in range(d)]
    lam = [p[k] - d for k in range(d)] + [0]
    mu = [conj[k] - d for k in range(d)] + [0]
    return all(min(lam[k] - lam[k + 1], mu[k] - mu[k + 1]) == 0 for k in range(d))


def gf_coeffs(N):
    out = [0] * (N + 1)
    r = 0
    while r * r <= N:
        ser = [0] * (N + 1)
        ser[r * r] = 1
        for k in range(1, r + 1):
            for i in range(N, k - 1, -1):  # times (1 + q^k)
                ser[i] += ser[i - k]
            for i in range(k, N + 1):  # divide by (1 - q^k)
                ser[i] += ser[i - k]
        out = [a + b for a, b in zip(out, ser)]
        r += 1
    return out


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    best = {}
    count_min = defaultdict(int)
    for n in range(N + 1):
        for p in partitions(n):
            v = rank_vector(p)
            if v not in best:
                best[v] = n
            if best[v] == n:
                count_min[(v, n)] += 1
    brute = [0] * (N + 1)
    nonunique = 0
    for (v, n), c in count_min.items():
        brute[n] += c
        nonunique += c > 1
    gf = gf_coeffs(N)
    print("n   brute  gf")
    for n in range(N + 1):
        print(f"{n:3d} {brute[n]:6d} {gf[n]:6d} {'' if brute[n] == gf[n] else 'MISMATCH'}")
    print("all match:", brute == gf, "| rank vectors with a non-unique minimal partition:", nonunique)
    # set equality: basic partitions (by definition) == partitions satisfying the gap condition
    basic = {(n, p) for n in range(N + 1) for p in partitions(n) if best[rank_vector(p)] == n}
    gap = {(n, p) for n in range(N + 1) for p in partitions(n) if gap_condition(p)}
    print(f"set equality of basic partitions and gap-condition partitions for n <= {N}:",
          basic == gap, f"({len(basic)} partitions)")


if __name__ == "__main__":
    main()
