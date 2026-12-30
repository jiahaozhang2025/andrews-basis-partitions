"""Recompute every numerical claim made in paper.tex.

Run from this folder:  python -P check_numbers.py
Uses mpmath (50 digits), python-flint (exact integers) and fractions (exact rationals).
The authoritative check of the proof is the Lean formalization; this script only confirms that
the numbers quoted in the paper are the ones the proof uses.
"""

import math
import sys
from fractions import Fraction as Fr
from pathlib import Path

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from exact_check import p3_exact, B_exact  # noqa: E402

mp.mp.dps = 50
ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")


a = mp.mpf(103) / 50
s0 = mp.mpf(103) / 10000
nu = mp.mpf(283) / 100  # called nu in the paper
C = mp.pi ** 2 / 9
e = mp.e

# --- Section 4: the step inequality -------------------------------------------------------------
f1 = 2 * s0 / (3 * nu) + s0 * (nu + s0) / 12
f2 = (nu + s0) * (a ** 2 / 4 + s0 ** 2) * (s0 + 1) ** 2 * s0 ** 5 * (40320 * 4 ** 8 / a ** 16)
f3 = mp.pi ** 2 * s0 / a ** 2 + 16 * (16 + s0) * (32 + s0) * s0 ** 2 / (720 * a ** 2)
f4 = 60 / (e * a ** 4) * (625 * mp.pi ** 2 * s0 ** 2 / 256 + 20 * (20 + s0) * (40 + s0) * s0 ** 3 / 720)
Phi = f1 + f2 + f3 + f4
print("Phi parts at s0:", [mp.nstr(x, 8) for x in (f1, f2, f3, f4)])
check("f1 <= 0.0048644", f1 <= mp.mpf("0.0048644"), mp.nstr(f1, 10))
check("f2 <= 0.00001", f2 <= mp.mpf("0.00001"), mp.nstr(f2, 6))
check("f3 <= 0.024241", f3 <= mp.mpf("0.024241"), mp.nstr(f3, 10))
check("f4 <= 0.0031632", f4 <= mp.mpf("0.0031632"), mp.nstr(f4, 10))
check("Phi(s0) <= 0.0322786", Phi <= mp.mpf("0.0322786"), mp.nstr(Phi, 10))
gap = C - a ** 2 / 4
check("C - a^2/4 > 0.0322786", gap > mp.mpf("0.0322786"), mp.nstr(gap, 10))
print("  margin C - a^2/4 - Phi(s0) =", mp.nstr(gap - Phi, 6))
check("a < 2 sqrt(C) = 2 pi/3", a < 2 * mp.pi / 3, mp.nstr(2 * mp.pi / 3, 10))
check("403 < e^6", 403 < mp.e ** 6, mp.nstr(mp.e ** 6, 10))
# M <= n for s <= s0: nu s + s^2 <= a^2/4
check("nu s0 + s0^2 <= a^2/4", nu * s0 + s0 ** 2 <= a ** 2 / 4)

# --- Lemma 2.3 (sqrt) identity ------------------------------------------------------------------
import sympy as sp  # noqa: E402

x = sp.symbols("x")
P = 1 - x / 2 - x ** 2 / 8 - 3 * x ** 3 / 8
check("1-x-P^2 = x^3(1-x)(9x^2+15x+40)/64",
      sp.expand(1 - x - P ** 2 - x ** 3 * (1 - x) * (9 * x ** 2 + 15 * x + 40) / 64) == 0)

# --- Lemma 2.2: coefficients of the A_2 inequality (k < 60, exact) ---------------------------------
def c_(j):
    return Fr(0) if j < 2 else Fr(2 ** (4 * j) - 2 ** (2 * j + 2), 8 * math.factorial(2 * j))


def ell(k):
    return Fr(3) if k == 2 else (Fr(0) if k < 2 else Fr(4 ** (k - 2), math.factorial(2 * k - 4)))


good = all(3 * c_(k) + c_(k - 2) / 15 - ell(k) >= 0 for k in range(0, 60))
check("Lemma 2.2 coefficients r_k >= l_k for k < 60", good)
check("Lemma 2.2 sharp at k=2,3,4", [3 * c_(k) + c_(k - 2) / 15 for k in (2, 3, 4)] == [ell(k) for k in (2, 3, 4)])

# --- Section 5: upper bound for B ---------------------------------------------------------------
v = sp.symbols("v")
v0 = sp.Rational(381, 625)
ell_ = sp.Rational(11881, 10000)
check("log(1250/381) <= 11881/10000", mp.log(mp.mpf(1250) / 381) <= mp.mpf(11881) / 10000,
      mp.nstr(mp.log(mp.mpf(1250) / 381), 10))
Pv = sp.Rational(4843, 5000) - sp.Rational(5, 6) * (v - sp.Rational(61, 100)) ** 2 - (-v ** 2 + ell_ * v + v0 + v ** 3 / 36)
cc = sp.Rational(6062, 10000)
Q = sp.expand(Pv - (2 - v) * (v - cc) ** 2 / 36)
Qp = sp.Poly(Q, v)
print("  Q(v) =", Qp.as_expr())
A2, A1, A0 = [Qp.coeff_monomial(v ** k) for k in (2, 1, 0)]
check("Q has degree 2, positive leading coefficient", Qp.degree() == 2 and A2 > 0)
disc = A1 ** 2 - 4 * A2 * A0
check("Q has negative discriminant", disc < 0, f"disc = {sp.nsimplify(disc)} ~ {float(disc):.3e}")
print("  min of Q =", float(A0 - A1 ** 2 / (4 * A2)))

# tangent-line / psi check numerically: psi(v) <= 0.9686 - 5/6 (v - .61)^2 on a grid of (0, 2]
psi = lambda t: -t ** 2 + t * mp.log(2) - t * mp.log(t) + t + t ** 3 / 36  # noqa: E731
worst = min(mp.mpf(4843) / 5000 - mp.mpf(5) / 6 * (t - mp.mpf(61) / 100) ** 2 - psi(t)
            for t in [mp.mpf(i) / 2000 for i in range(1, 4001)])
check("grid: psibar - 5/6(v-0.61)^2 - psi(v) >= 0 on (0,2]", worst >= 0, mp.nstr(worst, 6))
vmax = mp.findroot(lambda t: mp.diff(psi, t), 0.6)
print("  max psi =", mp.nstr(psi(vmax), 10), "at v =", mp.nstr(vmax, 8))

rho = mp.e ** -2 * mp.coth(mp.mpf(1) / 2)
check("e^-2 coth(1/2) <= 293/1000", rho <= mp.mpf(293) / 1000, mp.nstr(rho, 10))
check("beta = 1 + 1/(1 - 293/1000) = 1707/707", 1 + Fr(1) / (1 - Fr(293, 1000)) == Fr(1707, 707))

# phi* of the dilogarithm form and Kotesovec's constant
h = lambda t: mp.log((1 + mp.e ** -t) / (1 - mp.e ** -t))  # noqa: E731
phi = lambda t: -t ** 2 + mp.pi ** 2 / 4 + mp.polylog(2, -mp.e ** -t) - mp.polylog(2, mp.e ** -t)  # noqa: E731
vs = mp.findroot(lambda t: h(t) - 2 * t, 0.6)
phistar = phi(vs)
r = mp.findroot(lambda t: t ** 2 * (1 + t) - (1 - t), 0.5)
logd = 2 * mp.sqrt(mp.log(r) ** 2 - mp.polylog(2, -r ** 2) + mp.polylog(2, r ** 2))
print("  phi* =", mp.nstr(phistar, 12), " 2 sqrt(phi*) =", mp.nstr(2 * mp.sqrt(phistar), 12),
      " log d (OEIS A376841) =", mp.nstr(logd, 12), " d =", mp.nstr(mp.e ** logd, 12))
print("  2 sqrt(psibar) =", mp.nstr(2 * mp.sqrt(mp.mpf(4843) / 5000), 10),
      " 2 pi/3 =", mp.nstr(2 * mp.pi / 3, 10))

# --- Section 6: assembly ------------------------------------------------------------------------
c = Fr(242107, 123000)
gamma = Fr(103, 50) - c
check("c = t n/y + psibar/(t y) at t = (123/125)/y", Fr(123, 125) + Fr(4843, 5000) * Fr(125, 123) == c)
check("gamma = 11273/123000", gamma == Fr(11273, 123000))
check("e^(100 gamma) >= 9400", mp.e ** (100 * mp.mpf(11273) / 123000) >= 9400,
      mp.nstr(mp.e ** (100 * mp.mpf(11273) / 123000), 8))
check("sqrt(50 pi/41) <= 1.958", mp.sqrt(50 * mp.pi / 41) <= mp.mpf("1.958"), mp.nstr(mp.sqrt(50 * mp.pi / 41), 8))
lhs100 = 403 * (Fr(1707, 707) + Fr(1958, 1000) * 10)
check("403(beta + 1.958*10) < 9400 at y = 100", lhs100 < 9400, f"{float(lhs100):.2f}")
check("slopes: 403*1.958/20 < 9400*gamma", Fr(403) * Fr(1958, 1000) / 20 < 9400 * gamma,
      f"{403 * 1.958 / 20:.2f} vs {float(9400 * gamma):.2f}")

# --- Computations below 10^4 --------------------------------------------------------------------
N = 10000
p3 = p3_exact(N)
B = B_exact(N)
check("p3(n) = B(n) for n <= 3", all(p3[n] == B[n] for n in range(4)), str([(int(p3[n]), int(B[n])) for n in range(4)]))
check("p3(n) > B(n) for 4 <= n < 10^4", all(p3[n] > B[n] for n in range(4, N)))
diffs = [(int(p3[n] - B[n]), n) for n in range(4, N)]
print("  smallest difference:", min(diffs), " n with difference 1:", [n for d, n in diffs if d == 1])
ratios = min((Fr(int(p3[n]), int(B[n])), n) for n in range(4, N))
print("  smallest ratio p3/B for 4<=n<10^4:", ratios[0], "at n =", ratios[1])
print("  first values of p3 - B:", [int(p3[n] - B[n]) for n in range(0, 16)])
margins = []
for m in range(N):
    lp = mp.log(403 * int(p3[m]))
    margins.append((lp - a * mp.sqrt(m), m))
mn = min(margins)
check("403 p3(m) >= e^(a sqrt m) for m < 10^4", mn[0] > 0, f"min log margin {mp.nstr(mn[0], 6)} at m = {mn[1]}")
print("  log(p3/B) at n = 9999:", mp.nstr(mp.log(int(p3[N - 1])) - mp.log(int(B[N - 1])), 6))
# The Lean kernel counts partitions into parts <= 1000 not divisible by 3; check that this smaller
# count already satisfies both finite statements (it equals p3(m) for m <= 1000).
q = [0] * N
q[0] = 1
for part in range(1, 1001):
    if part % 3:
        for i in range(part, N):
            q[i] += q[i - part]
check("p3 with parts <= 1000 equals p3 for m <= 1000", all(q[m] == int(p3[m]) for m in range(1001)))
check("B(n) < p3^{<=1000}(n) for 4 <= n < 10^4", all(q[n] > int(B[n]) for n in range(4, N)))
mn2 = min((mp.log(403 * q[m]) - a * mp.sqrt(m), m) for m in range(N))
check("403 p3^{<=1000}(m) >= e^(a sqrt m) for m < 10^4", mn2[0] > 0, f"min log margin {mp.nstr(mn2[0], 6)} at m = {mn2[1]}")

# --- Numbers quoted in the text (added after referee round 1) ------------------------------------
print("\n-- numbers quoted in the text --")
mp.mp.dps = 50
# Lemma 5.3 remarks: maximum of psi, its location, the gap to psibar, the discriminant of Q
psi50 = lambda v: -v ** 2 + v * mp.log(2) - v * mp.log(v) + v + v ** 3 / 36  # noqa: E731
vmax50 = mp.findroot(lambda v: mp.diff(psi50, v), 0.61)
check("argmax psi = 0.60956...", mp.nstr(vmax50, 5) == "0.60956", mp.nstr(vmax50, 10))
check("max psi = 0.9685459...", mp.nstr(psi50(vmax50), 7) == "0.9685459", mp.nstr(psi50(vmax50), 10))
gap54 = mp.mpf(4843) / 5000 - psi50(vmax50)
check("psibar - max psi ~ 5.4e-5", mp.mpf("5.35e-5") <= gap54 < mp.mpf("5.45e-5"), mp.nstr(gap54, 6))
check("disc Q = -1.618...e-5", str(float(disc)).startswith("-1.618"), f"{float(disc):.6e}")
# Remark 5.4: saddle point, closed form of phi*, Kotesovec's constant
h50 = lambda w: mp.log((1 + mp.e ** -w) / (1 - mp.e ** -w))  # noqa: E731
r50 = mp.findroot(lambda x: x ** 2 * (1 + x) - (1 - x), 0.5)
v50 = -mp.log(r50)
check("h(v*) = 2 v* at v* = -log r", abs(h50(v50) - 2 * v50) < mp.mpf(10) ** -40)
check("r = 0.5436890...", mp.nstr(r50, 7) == "0.543689", mp.nstr(r50, 12))
phi_quad = -v50 ** 2 + mp.quad(h50, [0, v50])
phi_closed = mp.pi ** 2 / 4 - mp.log(r50) ** 2 + mp.polylog(2, -r50) - mp.polylog(2, r50)
phi_oeis = mp.log(r50) ** 2 - mp.polylog(2, -r50 ** 2) + mp.polylog(2, r50 ** 2)
check("phi* by quadrature = pi^2/4 - log^2 r + Li2(-r) - Li2(r) (40 digits)",
      abs(phi_quad - phi_closed) < mp.mpf(10) ** -40, mp.nstr(phi_quad, 20))
check("phi* = log^2 r - Li2(-r^2) + Li2(r^2) numerically (40 digits)", abs(phi_closed - phi_oeis) < mp.mpf(10) ** -40)
K50 = mp.e ** (2 * mp.sqrt(phi_closed))
check("e^(2 sqrt phi*) = 7.1578741786143524880...", mp.nstr(K50, 25).startswith("7.1578741786143524880"),
      mp.nstr(K50, 25))
check("phi* = 0.9684656..., 2 sqrt(phi*) = 1.9682130...",
      mp.nstr(phi_closed, 7) == "0.9684656" and mp.nstr(2 * mp.sqrt(phi_closed), 8) == "1.968213")
check("2 sqrt(psibar) - log K ~ 1.4e-4",
      abs(2 * mp.sqrt(mp.mpf(4843) / 5000) - 2 * mp.sqrt(phi_closed) - mp.mpf("1.4e-4")) < mp.mpf("0.05e-4"))
check("2 pi/3 - log K = 0.126...", mp.nstr(2 * mp.pi / 3 - 2 * mp.sqrt(phi_closed), 3) == "0.126",
      mp.nstr(2 * mp.pi / 3 - 2 * mp.sqrt(phi_closed), 6))
# Corollary 1.4
kap = Fr(242107, 123000)
check("Corollary: kappa = 1.968349... <= 1.9684", kap <= Fr(19684, 10000) and str(float(kap)).startswith("1.968349"),
      str(float(kap)))
check("Corollary: beta < 2.42 and sqrt(50 pi/41) <= 1.96", Fr(1707, 707) < Fr(242, 100) and mp.sqrt(50 * mp.pi / 41) <= mp.mpf("1.96"))
check("Corollary: t = (123/125) n^(-1/2) <= 1 for n >= 1", Fr(123, 125) <= 1)
# Section 6, last paragraph (added after referee round 2): the Corollary's form suffices for n >= 10^4
lhs100 = mp.e ** ((a - mp.mpf("1.9684")) * 100)
rhs100 = 403 * (mp.mpf("2.42") + mp.mpf("1.96") * 10)
check("Corollary suffices: e^(9.16) = 9509.0... > 8874.0... = 403(2.42 + 1.96*10)",
      lhs100 > rhs100 and mp.nstr(lhs100, 5) == "9509.1" and mp.nstr(rhs100, 6) == "8874.06",
      f"{mp.nstr(lhs100, 8)} vs {mp.nstr(rhs100, 8)}")
check("Corollary suffices: a - 1.9684 = 0.0916", Fr(103, 50) - Fr(19684, 10000) == Fr(916, 10000))
dlog = lambda Y: mp.mpf("0.98") / (mp.sqrt(Y) * (mp.mpf("2.42") + mp.mpf("1.96") * mp.sqrt(Y)))  # noqa: E731
check("Corollary suffices: d/dY log(2.42 + 1.96 sqrt Y) = 0.98/(sqrt Y (2.42 + 1.96 sqrt Y)), < 0.005 at Y = 100",
      abs(mp.diff(lambda Y: mp.log(mp.mpf("2.42") + mp.mpf("1.96") * mp.sqrt(Y)), 150) - dlog(150)) < mp.mpf(10) ** -30
      and dlog(100) < mp.mpf("0.005") and dlog(400) < dlog(100), mp.nstr(dlog(100), 6))
# Remark 5.4 (added after referee round 2): Landen's identity, and the step from it to Kotesovec's closed form
chi = lambda x: (mp.polylog(2, x) - mp.polylog(2, -x)) / 2  # noqa: E731
landen = lambda x: chi(x) + chi((1 - x) / (1 + x)) - mp.pi ** 2 / 8 - mp.log(x) * mp.log((1 + x) / (1 - x)) / 2  # noqa: E731
check("Landen: chi(x) + chi((1-x)/(1+x)) = pi^2/8 + (1/2) log x log((1+x)/(1-x)) at x = 0.1, 0.5, r, 0.9",
      all(abs(landen(x)) < mp.mpf(10) ** -40 for x in (mp.mpf("0.1"), mp.mpf("0.5"), r50, mp.mpf("0.9"))))
check("(1 - r)/(1 + r) = r^2", abs((1 - r50) / (1 + r50) - r50 ** 2) < mp.mpf(10) ** -40)
# Remark (thresholds): with the best t, the bounds first give p3 > B at n = 9826; margin 0.076 at 10^4
mp.mp.dps = 30
psb = mp.mpf(4843) / 5000
bet = mp.mpf(1707) / 707
def log_upper(n):
    f = lambda t: n * t + psb / t + mp.log(bet + mp.sqrt(6 * mp.pi / (5 * t)))  # noqa: E731
    k6 = mp.sqrt(6 * mp.pi / 5)
    df = lambda t: n - psb / t ** 2 - (k6 / 2) * t ** mp.mpf(-1.5) / (bet + k6 / mp.sqrt(t))  # noqa: E731
    t0 = mp.sqrt(psb / n)
    tb = mp.findroot(df, (t0 / 2, 2 * t0), solver="anderson")
    assert 0 < tb <= 1
    return f(tb)
def bound_gap(n):
    return a * mp.sqrt(n) - mp.log(403) - log_upper(n)
good_from = None
for n in range(9700, 10001):
    if bound_gap(n) > 0:
        if good_from is None:
            good_from = n
    else:
        good_from = None
check("bounds first imply p3 > B at n = 9826 (best t)", good_from == 9826, str(good_from))
check("bound gap at n = 10^4 is 0.076...", mp.nstr(bound_gap(10000), 2) == "0.076", mp.nstr(bound_gap(10000), 6))
# Section 1.1: ratio at n = 10^5 from the bounds of Section 6, and its growth afterwards
gam = mp.mpf(11273) / 123000
fY = lambda Y: gam * Y - mp.log(403) - mp.log(bet + mp.sqrt(50 * mp.pi / 41) * mp.sqrt(Y))  # noqa: E731
check("Section 6 bounds give log(p3/B) > 19 at n = 10^5", fY(mp.sqrt(10 ** 5)) > 19, mp.nstr(fY(mp.sqrt(10 ** 5)), 6))
check("... and the bound increases in Y for Y >= 100 (gamma > 1/(2Y))", gam > mp.mpf(1) / 200)
# Section 1.1: exact ratio data up to 10^5 (from ../data/exact_100000.csv, written by ../scripts/exact_check.py)
rows = []
with open(Path(__file__).resolve().parent.parent / "data" / "exact_100000.csv") as fh:
    next(fh)
    for line in fh:
        nn, _, _, lr = line.strip().split(",")
        rows.append((int(nn), mp.mpf(lr)))
lr4 = [(lr, nn) for nn, lr in rows if nn >= 4]
check("csv covers 1..10^5", rows[0][0] == 1 and rows[-1][0] == 10 ** 5 and len(rows) == 10 ** 5)
check("min log(p3/B) over 4 <= n <= 10^5 is log(9/8) at n = 7",
      min(lr4)[1] == 7 and abs(min(lr4)[0] - mp.log(mp.mpf(9) / 8)) < mp.mpf("1e-9"), mp.nstr(min(lr4)[0], 10))
check("p3 - B = 1 exactly for 4 <= n <= 7 and > 1 for 8 <= n < 10^4",
      all(p3[n] - B[n] == 1 for n in range(4, 8)) and all(p3[n] - B[n] > 1 for n in range(8, N)))
lrd = dict(rows)
nonmono = [nn for nn in range(15, 10 ** 5) if lrd[nn + 1] <= lrd[nn]]
check("log(p3/B) strictly increasing for 15 <= n <= 10^5", not nonmono, str(nonmono[:10]))
nonmono_small = [nn for nn in range(4, 15) if lrd[nn + 1] <= lrd[nn]]
print("  4 <= n < 15 with log ratio not increasing at n+1:", nonmono_small)
check("log(p3/B) at n = 9999 is about 12.47", mp.nstr(lrd[9999], 4) == "12.47", mp.nstr(lrd[9999], 8))
# Section 7: the modulus of the independent computation is prime
check("2147483629 is prime", sp.isprime(2147483629))

print("\nALL PASS" if ok else "\nSOME CHECK FAILED")
