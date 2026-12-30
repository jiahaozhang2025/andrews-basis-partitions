"""Round-2 referee: numerical sanity checks of the inequalities themselves (not just constants).

* Proposition (induction step) at n = 10^4 and a few larger n: the actual X versus n, and the
  intermediate bounds of Lemmas W and M.
* Theorem (lower bound) e^{a sqrt n} <= 403 p3(n) and Corollary / Theorem (upper bound) for all
  n <= 10^5 against exact values.
* Lemma Gauss sum and Lemma psi on random inputs.
"""
import math
import random
import sys
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from r2_exact import partitions_p, p3_from_p, basis_by_nsw_recurrence, log_int  # noqa: E402

out = []
a = 2.06
psib = 4843 / 5000
beta = 1707 / 707


def sigma3_table(n):
    s = [0] * (n + 1)
    for d in range(1, n + 1):
        if d % 3:
            for k in range(d, n + 1, d):
                s[k] += d
    return s


for n in (10 ** 4, 2 * 10 ** 4, 10 ** 5):
    s = a / (2 * math.sqrt(n))
    sig = sigma3_table(n)
    W = sum(sig[k] * math.exp(-s * k) for k in range(1, n + 1))
    M2 = sum(sig[k] * k ** 2 * math.exp(-s * k) for k in range(1, n + 1))
    M3 = sum(sig[k] * k ** 3 * math.exp(-s * k) for k in range(1, n + 1))
    X = W - s / (4 * n) * M2 - 3 * s / (4 * n * n) * M3
    nu, U = 2.83, 16
    M = math.ceil(nu / s)
    Theta = (n + 1) * (1 + 1 / s) ** 2 * math.exp(-s * n)
    Wlow = 2 / (3 * s * s) * (math.pi ** 2 / 6 - 1 / M) - M / 12 - M * Theta
    M2p = lambda sg: math.pi ** 2 / sg ** 4 + (U / sg) * (U / sg + 1) * (2 * U / sg + 1) / 720
    M3up = 5 / (math.e * s) * M2p(4 * s / 5)
    # exact sum of e^{a sqrt(n-k)} sigma3(k) versus n e^{a sqrt n}, in log form
    lhs = math.log(n) + a * math.sqrt(n)
    mx = max(a * math.sqrt(n - k) for k in range(1, n + 1))
    rhs = mx + math.log(sum(sig[k] * math.exp(a * math.sqrt(n - k) - mx) for k in range(1, n + 1)))
    out.append(f"n={n}: s^2 X = {s*s*X:.6f}, s^2 n = {s*s*n:.6f} (=a^2/4), C - Phi-type lower bound "
               f"checks: W={W:.6g} >= {Wlow:.6g}: {W >= Wlow}; M2={M2:.6g} <= {M2p(s):.6g}: {M2 <= M2p(s)};"
               f" M3={M3:.6g} <= {M3up:.6g}: {M3 <= M3up}; X/n = {X/n:.6f}")
    out.append(f"   step inequality: log(sum sigma3 e^(a sqrt(n-k))) - log(n e^(a sqrt n)) = {rhs - lhs:.6f}")

N = 100000
p = partitions_p(N)
p3 = p3_from_p(p, N)
B = basis_by_nsw_recurrence(N)
lowmargin = min((log_int(403 * p3[n]) - a * math.sqrt(n), n) for n in range(N + 1))
out.append(f"Thm lower: min over n<=1e5 of log(403 p3(n)) - a sqrt n = {lowmargin}")
cor = min(((math.log(2.42 + 1.96 * n ** 0.25) + 1.9684 * math.sqrt(n)) - log_int(B[n]), n)
          for n in range(N + 1))
out.append(f"Corollary: min over n<=1e5 of log(bound) - log B(n) = {cor}")


def thm_upper_log(n, t):
    return n * t + psib / t + math.log(beta + math.sqrt(6 * math.pi / (5 * t)))


worst = min((thm_upper_log(n, t) - log_int(B[n]), n, t) for n in (1, 2, 5, 10, 100, 1000, 10000, 100000)
            for t in (0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 1.0))
out.append(f"Thm upper: min of log(bound) - log B(n) over a grid of (n,t) = {worst}")
out.append(f"Thm upper at n=1e5, t=123/(125*sqrt n): log(bound/B) = "
           f"{thm_upper_log(N, 123 / (125 * math.sqrt(N))) - log_int(B[N]):.4f}")

# Lemma Gauss: random tests
random.seed(1)
bad = 0
for _ in range(20000):
    b = 10 ** random.uniform(-3, 1)
    th = random.uniform(0, 50)
    L = random.randint(0, 200)
    ssum = sum(math.exp(-b * (r - th) ** 2) for r in range(L))
    if ssum > 1 + math.sqrt(math.pi / b) + 1e-12:
        bad += 1
out.append(f"Lemma Gauss random violations: {bad}")

# Lemma prod: product of g(kt) vs exp(F(rt)/t)
mp.mp.dps = 30


def F(v):
    return 0 if v == 0 else v * math.log(2) - v * math.log(v) + v + v ** 3 / 36


badp = 0
for t in (0.003, 0.01, 0.05, 0.2, 1.0):
    lg = 0.0
    for r in range(1, int(5 / t) + 1):
        kt = r * t
        lg += math.log((1 + math.exp(-kt)) / (1 - math.exp(-kt)))
        if lg > F(r * t) / t + 1e-9:
            badp += 1
out.append(f"Lemma prod violations on grid: {badp}")

txt = "\n".join(out)
(Path(__file__).resolve().parent / "r2_sanity_out.txt").write_text(txt + "\n")
print(txt)
