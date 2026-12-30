"""Exact check of Andrews' conjecture p3(n) > B(n) for 4 <= n <= N.

p3(n): partitions of n with no part divisible by 3 (OEIS A000726),
       generating function (q^3;q^3)_inf / (q;q)_inf.
B(n):  basis partitions of n (OEIS A066447),
       generating function sum_{r>=0} q^(r^2) prod_{k=1}^r (1+q^k)/(1-q^k)
       (Nolan, Savage, Wilf, Discrete Math. 179 (1998) 277-283, as cited by OEIS).

Method 1 (exact, python-flint big integers):
  p3 = (pentagonal series in q^3) * (1 / pentagonal series in q), truncated.
  B  = Horner form  T_{R+1} = 1,  T_r = 1 + q^(2r-1) * (1+q^r)/(1-q^r) * T_r+1,  B = T_1,
       using (1+q^r)/(1-q^r) = 1 + 2 sum_{j>=1} q^(jr).
Method 2 (independent, modulo a prime, numpy):
  p3 = product over parts k (k not divisible by 3) of 1/(1-q^k), by strided prefix sums.
  B  = forward sum over r of q^(r^2) * P_r, with P_r = P_(r-1) * (1+q^r) / (1-q^r).
The two methods share no code. Both are compared with the OEIS b-files.

Usage: python -P exact_check.py N
Writes data/exact_N.csv  (n, log p3, log B, log(p3/B)) and data/exact_N_summary.txt.
"""
import math
import sys
import time
from pathlib import Path

import flint
import numpy as np
from flint import fmpz_poly, fmpz_series

HERE = Path(__file__).resolve().parent.parent
DATA = HERE / "data"


def pentagonal(N, step=1):
    """(q^step; q^step)_inf truncated to degree <= N, as a coefficient list."""
    c = [0] * (N + 1)
    c[0] = 1
    k = 1
    while True:
        g1 = k * (3 * k - 1) // 2 * step
        g2 = k * (3 * k + 1) // 2 * step
        if g1 > N:
            break
        s = -1 if k % 2 else 1
        c[g1] += s
        if g2 <= N:
            c[g2] += s
        k += 1
    return c


def p3_exact(N):
    flint.ctx.cap = N + 1  # fmpz_series precision is the global cap, not the prec= argument
    inv = 1 / fmpz_series(pentagonal(N), prec=N + 1)  # 1/(q;q)_inf = sum p(n) q^n
    assert inv.prec >= N + 1, inv.prec
    A = fmpz_poly([int(inv[i]) for i in range(N + 1)])
    E3 = fmpz_poly(pentagonal(N, 3))
    prod = A.mul_low(E3, N + 1)
    return [int(prod[i]) for i in range(N + 1)]


def B_exact(N):
    R = math.isqrt(N)
    T = fmpz_poly([1])
    for r in range(R, 0, -1):
        L = N + 1 - (r - 1) ** 2  # T_r is needed only modulo q^L
        F = [0] * L
        F[0] = 1
        for j in range(r, L, r):
            F[j] = 2
        U = fmpz_poly(F).mul_low(T, L)
        sh = 2 * r - 1
        coeffs = [1] + [0] * (sh - 1) + [int(U[i]) for i in range(max(0, L - sh))]
        T = fmpz_poly(coeffs[:L])
    return [int(T[i]) for i in range(N + 1)]


def p3_mod(N, p):
    a = np.zeros(N + 1, dtype=np.int64)
    a[0] = 1
    for k in range(1, N + 1):
        if k % 3 == 0:
            continue
        m = -(-(N + 1) // k)
        buf = np.zeros(m * k, dtype=np.int64)
        buf[: N + 1] = a
        buf = np.cumsum(buf.reshape(m, k), axis=0) % p  # a[i] += a[i-k], i increasing
        a = buf.reshape(-1)[: N + 1].copy()
    return a


def B_mod(N, p):
    out = np.zeros(N + 1, dtype=np.int64)
    P = np.zeros(N + 1, dtype=np.int64)
    P[0] = 1
    out[0] = 1
    r = 1
    while r * r <= N:
        L = N + 1 - r * r
        Q = P[:L].copy()
        if L > r:
            Q[r:] = (Q[r:] + P[: L - r]) % p  # times (1 + q^r)
        m = -(-L // r)
        buf = np.zeros(m * r, dtype=np.int64)
        buf[:L] = Q
        Q = (np.cumsum(buf.reshape(m, r), axis=0) % p).reshape(-1)[:L]  # divide by (1 - q^r)
        out[r * r:] = (out[r * r:] + Q) % p
        P = np.zeros(N + 1, dtype=np.int64)
        P[:L] = Q
        r += 1
    return out


def read_bfile(path):
    vals = {}
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        n, v = line.split()
        vals[int(n)] = int(v)
    return vals


def log_int(x):
    b = x.bit_length()
    if b < 1000:
        return math.log(x)
    return math.log(x >> (b - 60)) + (b - 60) * math.log(2)


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    PR = 2_147_483_629  # prime below 2^31; cumsums stay below 2^63
    t0 = time.time()
    p3 = p3_exact(N)
    t1 = time.time()
    B = B_exact(N)
    t2 = time.time()
    print(f"exact p3: {t1 - t0:.1f}s, exact B: {t2 - t1:.1f}s", flush=True)

    p3m = p3_mod(N, PR)
    Bm = B_mod(N, PR)
    t3 = time.time()
    print(f"mod-p cross-check methods: {t3 - t2:.1f}s", flush=True)
    bad_p3 = [n for n in range(N + 1) if p3[n] % PR != p3m[n]]
    bad_B = [n for n in range(N + 1) if B[n] % PR != Bm[n]]

    oe = DATA / "oeis"
    b726 = read_bfile(oe / "b000726.txt")
    b447 = read_bfile(oe / "b066447.txt")
    b636 = read_bfile(oe / "b350636.txt")
    mis726 = [n for n, v in b726.items() if n <= N and p3[n] != v]
    mis447 = [n for n, v in b447.items() if n <= N and B[n] != v]
    mis636 = [n for n, v in b636.items() if n <= N and p3[n] - B[n] != v]

    fails = [n for n in range(4, N + 1) if p3[n] <= B[n]]
    small = [(n, p3[n], B[n]) for n in range(0, 4)]

    rows = ["n,log_p3,log_B,log_ratio"]
    for n in range(1, N + 1):
        lp, lb = log_int(p3[n]), log_int(B[n])
        rows.append(f"{n},{lp:.12g},{lb:.12g},{lp - lb:.12g}")
    (DATA / f"exact_{N}.csv").write_text("\n".join(rows) + "\n")

    lines = [
        f"N = {N}",
        f"exact computation (python-flint big integers) vs independent mod-{PR} computation:",
        f"  p3 mismatches: {len(bad_p3)}  {bad_p3[:10]}",
        f"  B  mismatches: {len(bad_B)}  {bad_B[:10]}",
        f"OEIS b-file comparison (entries with n <= N):",
        f"  A000726 (p3): {sum(1 for n in b726 if n <= N)} compared, {len(mis726)} mismatches {mis726[:10]}",
        f"  A066447 (B):  {sum(1 for n in b447 if n <= N)} compared, {len(mis447)} mismatches {mis447[:10]}",
        f"  A350636 (p3-B): {sum(1 for n in b636 if n <= N)} compared, {len(mis636)} mismatches {mis636[:10]}",
        f"n = 0..3: (n, p3, B) = {small}",
        f"n in [4, N] with p3(n) <= B(n): {len(fails)}  {fails[:20]}",
        f"min over 4<=n<=N of p3(n) - B(n): " + str(min((p3[n] - B[n], n) for n in range(4, N + 1))),
        f"digits of p3(N), B(N): {len(str(p3[N]))}, {len(str(B[N]))}",
        f"p3(N) mod 1e9+7 = {p3[N] % 1_000_000_007}, B(N) mod 1e9+7 = {B[N] % 1_000_000_007}",
        f"total time {time.time() - t0:.1f}s",
    ]
    (DATA / f"exact_{N}_summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
