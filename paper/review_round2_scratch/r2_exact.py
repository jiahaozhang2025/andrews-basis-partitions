"""Round-2 referee: independent exact computation of p3(n) and B(n).

Written from scratch for the review; shares no code with check_numbers.py or exact_check.py.

p3: Euler's pentagonal recurrence for p(n), then multiplication by (q^3;q^3)_inf (sparse).
B : the Nolan-Savage-Wilf recurrence b(n,d) = b(n-d,d) + b(n-2d+1,d-1) + b(n-3d+1,d-1)
    (Corollary 3 of their paper), summed over d -- a different algorithm from the product
    formula used in the paper's program.
Also: brute-force check of the *definition* of basis partitions for small n, and the variant
with ranks taken up to the number of parts.

Usage: python -P r2_exact.py N      (N = 100000 takes a few minutes)
Writes r2_exact_N.txt (summary).
"""
import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def partitions_p(N):
    p = [0] * (N + 1)
    p[0] = 1
    pent = []
    k = 1
    while True:
        g1 = k * (3 * k - 1) // 2
        if g1 > N:
            break
        s = 1 if k % 2 else -1
        pent.append((g1, s))
        g2 = k * (3 * k + 1) // 2
        if g2 <= N:
            pent.append((g2, s))
        k += 1
    pent.sort()
    for n in range(1, N + 1):
        t = 0
        for g, s in pent:
            if g > n:
                break
            if s > 0:
                t += p[n - g]
            else:
                t -= p[n - g]
        p[n] = t
    return p


def p3_from_p(p, N):
    # (q^3;q^3)_inf = sum_j (-1)^j q^{3 j(3j-1)/2}, j in Z
    terms = [(0, 1)]
    k = 1
    while True:
        g1 = 3 * k * (3 * k - 1) // 2
        if g1 > N:
            break
        s = -1 if k % 2 else 1
        terms.append((g1, s))
        g2 = 3 * k * (3 * k + 1) // 2
        if g2 <= N:
            terms.append((g2, s))
        k += 1
    terms.sort()
    out = [0] * (N + 1)
    for n in range(N + 1):
        t = 0
        for g, s in terms:
            if g > n:
                break
            t += s * p[n - g]
        out[n] = t
    return out


def basis_by_nsw_recurrence(N):
    # b(n,d): basis partitions of n with Durfee side d.
    B = [0] * (N + 1)
    prev = [0] * (N + 1)  # d - 1 = 0
    prev[0] = 1
    B[0] = 1
    d = 1
    while d * d <= N:
        cur = [0] * (N + 1)
        for n in range(d * d, N + 1):
            v = 0
            if n - d >= 0:
                v += cur[n - d]
            if n - 2 * d + 1 >= 0:
                v += prev[n - 2 * d + 1]
            if n - 3 * d + 1 >= 0:
                v += prev[n - 3 * d + 1]
            cur[n] = v
        for n in range(N + 1):
            B[n] += cur[n]
        prev = cur
        d += 1
    return B


def p3_truncated(N, maxpart):
    a = [0] * (N + 1)
    a[0] = 1
    for k in range(1, maxpart + 1):
        if k % 3 == 0:
            continue
        for i in range(k, N + 1):
            a[i] += a[i - k]
    return a


# ---------------- brute force on the definition ----------------

def partitions_of(n, maxpart=None):
    if maxpart is None:
        maxpart = n
    if n == 0:
        yield ()
        return
    for first in range(min(n, maxpart), 0, -1):
        for rest in partitions_of(n - first, first):
            yield (first,) + rest


def conj(pi):
    if not pi:
        return ()
    return tuple(sum(1 for x in pi if x >= j) for j in range(1, pi[0] + 1))


def rank_vector(pi, upto="durfee"):
    pc = conj(pi)
    if upto == "durfee":
        d = sum(1 for k in range(len(pi)) if pi[k] >= k + 1)
    else:
        d = len(pi)
    get = lambda t, k: t[k] if k < len(t) else 0
    return tuple(get(pi, k) - get(pc, k) for k in range(d))


def brute_basis_counts(nmax, upto="durfee"):
    best = {}  # rank vector -> least size seen
    counts = [0] * (nmax + 1)
    allp = {n: list(partitions_of(n)) for n in range(nmax + 1)}
    for n in range(nmax + 1):
        for pi in allp[n]:
            rv = rank_vector(pi, upto)
            if rv not in best:
                best[rv] = n  # sizes processed in increasing order -> first seen is least
                counts[n] += 1
            elif best[rv] == n:
                counts[n] += 1  # a tie at the least size (should not happen by Gupta)
    return counts


def log_int(x):
    b = x.bit_length()
    if b < 900:
        return math.log(x)
    return math.log(x >> (b - 64)) + (b - 64) * math.log(2)


def read_bfile(path):
    vals = {}
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            n, v = line.split()
            vals[int(n)] = int(v)
    return vals


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    out = []
    t0 = time.time()
    p = partitions_p(N)
    p3 = p3_from_p(p, N)
    t1 = time.time()
    B = basis_by_nsw_recurrence(N)
    t2 = time.time()
    out.append(f"N={N}; p3 {t1-t0:.1f}s, B {t2-t1:.1f}s")

    # definition check
    bf = brute_basis_counts(22)
    bf_parts = brute_basis_counts(8, upto="parts")
    out.append(f"brute-force B(n), n<=22 (definition): {bf}")
    out.append(f"generating function B(n), n<=22:      {B[:23]}")
    out.append(f"agree: {bf == B[:23]}")
    out.append(f"variant with ranks up to number of parts, n<=8: {bf_parts}")

    # OEIS b-files
    oe = HERE.parent.parent / "data" / "oeis"
    b726 = read_bfile(oe / "b000726.txt")
    b447 = read_bfile(oe / "b066447.txt")
    b636 = read_bfile(oe / "b350636.txt")
    out.append("OEIS mismatches: A000726 %d/%d, A066447 %d/%d, A350636 %d/%d" % (
        sum(1 for n, v in b726.items() if n <= N and p3[n] != v), sum(1 for n in b726 if n <= N),
        sum(1 for n, v in b447.items() if n <= N and B[n] != v), sum(1 for n in b447 if n <= N),
        sum(1 for n, v in b636.items() if n <= N and p3[n] - B[n] != v), sum(1 for n in b636 if n <= N)))

    out.append(f"(n,p3,B) n<=12: {[(n, p3[n], B[n]) for n in range(13)]}")
    eq = [n for n in range(N + 1) if p3[n] == B[n]]
    bad = [n for n in range(4, N + 1) if p3[n] <= B[n]]
    out.append(f"n with p3=B: {eq}; n>=4 with p3<=B: {bad}")
    out.append(f"n in [4,N] with p3-B==1: {[n for n in range(4, N+1) if p3[n]-B[n]==1]}")
    # min ratio over n>=4: compare fractions exactly
    best = None
    for n in range(4, N + 1):
        if best is None or p3[n] * B[best] < p3[best] * B[n]:
            best = n
    out.append(f"min p3/B over 4<=n<=N at n={best}: {p3[best]}/{B[best]}")
    # where the ratio decreases
    dec = [n for n in range(5, N + 1) if p3[n] * B[n - 1] < p3[n - 1] * B[n]]
    out.append(f"n where p3(n)/B(n) < p3(n-1)/B(n-1): {dec[:40]} (count {len(dec)})")
    for n in (9999, 10000, N):
        if n <= N:
            lr = log_int(p3[n]) - log_int(B[n])
            out.append(f"log(p3/B) at n={n}: {lr:.6f}; /sqrt(n) = {lr/math.sqrt(n):.6f}")
    # (C2): log(403 p3(m)) - a sqrt(m), m < 10^4, and with parts <= 1000
    a = 2.06
    M = min(N, 9999)
    marg = [(log_int(403 * p3[m]) - a * math.sqrt(m), m) for m in range(0, M + 1)]
    marg.sort()
    out.append(f"(C2) smallest margins log(403 p3(m)) - a sqrt m, m<1e4: {marg[:5]}")
    if N >= 9999:
        pt = p3_truncated(9999, 1000)
        assert all(pt[m] == p3[m] for m in range(1001))
        margt = sorted((log_int(403 * pt[m]) - a * math.sqrt(m), m) for m in range(10000))
        out.append(f"(C2) with parts<=1000: smallest margins {margt[:3]}")
        badt = [m for m in range(4, 10000) if pt[m] <= B[m]]
        out.append(f"(C1) with parts<=1000: n in [4,9999] with p3^<=1000 <= B: {badt[:10]}")
        out.append(f"equality n<=3 with truncation: {[(pt[m], B[m]) for m in range(4)]}")
        out.append(f"bits: p3(9999) {p3[9999].bit_length()}, B(9999) {B[9999].bit_length()},"
                   f" p3^<=1000(9999) {pt[9999].bit_length()}")
    out.append(f"total {time.time()-t0:.1f}s")
    # (the per-n log ratios are not saved, to keep the folder small)
    txt = "\n".join(out)
    (HERE / f"r2_exact_{N}.txt").write_text(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
