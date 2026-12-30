"""Round-2 referee: independent recomputation of the analytic constants of paper.tex.

Written from scratch (does not use check_numbers.py). mpmath at 50 digits, sympy for exact
polynomial identities.
"""
from fractions import Fraction as Fr

import mpmath as mp
import sympy as sp

mp.mp.dps = 50
pi, e = mp.pi, mp.e
out = []


def P(label, val):
    out.append(f"{label}: {val}")


a = mp.mpf(103) / 50
psib = mp.mpf(4843) / 5000
beta = mp.mpf(1707) / 707
P("2pi/3", mp.nstr(2 * pi / 3, 12))
P("beta=1707/707", mp.nstr(beta, 12))
P("1+1000/707 == 1707/707", Fr(1) + Fr(1000, 707) == Fr(1707, 707))

# ---- Corollary / Section 5 constants
kappa_fr = Fr(123, 125) + Fr(4843, 5000) * Fr(125, 123)
P("kappa exact", kappa_fr)
kappa = mp.mpf(kappa_fr.numerator) / kappa_fr.denominator
P("kappa", mp.nstr(kappa, 12))
P("2 sqrt(psibar)", mp.nstr(2 * mp.sqrt(psib), 12))
P("sqrt(6pi*125/(5*123)) = sqrt(50pi/41)", mp.nstr(mp.sqrt(6 * pi * 125 / (5 * 123)), 12) + "  "
  + mp.nstr(mp.sqrt(50 * pi / 41), 12))
gam_fr = Fr(103, 50) - kappa_fr
P("gamma exact", gam_fr)
gam = mp.mpf(gam_fr.numerator) / gam_fr.denominator
P("gamma", mp.nstr(gam, 12))
P("e^(100 gamma)", mp.nstr(mp.exp(100 * gam), 12))
P("100*gamma = 9 + ?", Fr(100) * gam_fr - 9)
v1 = 403 * (beta + mp.mpf("1.958") * (5 + mp.mpf(100) / 20))
P("403(beta+1.958*10)", mp.nstr(v1, 10))
P("slope 403*1.958/20", mp.nstr(403 * mp.mpf("1.958") / 20, 10))
P("slope 9400 gamma", mp.nstr(9400 * gam, 10))

# ---- Section 4: Phi(s0)
nu = mp.mpf(283) / 100
U = mp.mpf(16)
s0 = mp.mpf(103) / 10000
C = pi ** 2 / 9
P("s0 = a/(2*100)", s0 == a / 200)


def Phi_terms(s):
    t12 = 2 * s / (3 * nu) + s * (nu + s) / 12
    t3 = mp.factorial(8) * mp.mpf(4) ** 8 / a ** 16 * (nu + s) * (a ** 2 / 4 + s ** 2) * (1 + s) ** 2 * s ** 5
    t45 = pi ** 2 * s / a ** 2 + U * (U + s) * (2 * U + s) * s ** 2 / (720 * a ** 2)
    t6 = 60 / (e * a ** 4) * (625 * pi ** 2 * s ** 2 / 256
                              + (mp.mpf(5) / 4 * U) * (mp.mpf(5) / 4 * U + s) * (mp.mpf(5) / 2 * U + s) * s ** 3 / 720)
    return t12, t3, t45, t6


t12, t3, t45, t6 = Phi_terms(s0)
Phi0 = t12 + t3 + t45 + t6
P("Phi terms 1+2, 3, 4+5, 6", [mp.nstr(x, 10) for x in (t12, t3, t45, t6)])
P("Phi(s0)", mp.nstr(Phi0, 10))
P("C - a^2/4", mp.nstr(C - a ** 2 / 4, 10))
P("margin C - a^2/4 - Phi(s0)", mp.nstr(C - a ** 2 / 4 - Phi0, 10))
P("nu*s0 + s0^2 <= a^2/4", nu * s0 + s0 ** 2 <= a ** 2 / 4)
# Lean's rational bounds per group
P("Lean group bounds sum (0.0048644+0.00001+0.024241+0.0031632)",
  Fr("0.0048644") + Fr("0.00001") + Fr("0.024241") + Fr("0.0031632"))
P("C lower bound with pi>3.141592, minus a^2/4", mp.nstr(mp.mpf("3.141592") ** 2 / 9 - a ** 2 / 4, 10))

# ---- Section 5: psi
v0 = mp.mpf(381) / 625
P("v0", v0)
P("log(1250/381)", mp.nstr(mp.log(mp.mpf(1250) / 381), 12))
P("2/v0 == 1250/381", Fr(2) / Fr(381, 625) == Fr(1250, 381))


def F(v):
    if v == 0:
        return mp.mpf(0)
    return v * mp.log(2) - v * mp.log(v) + v + v ** 3 / 36


def psi(v):
    return -v ** 2 + F(v)


vmax = mp.findroot(lambda v: mp.diff(psi, v), 0.6)
P("argmax psi", mp.nstr(vmax, 10))
P("max psi", mp.nstr(psi(vmax), 12))
P("psibar - max psi", mp.nstr(psib - psi(vmax), 6))
# Lemma psi numerically on a fine grid, and P(v) >= 0
worst = min((psib - mp.mpf(5) / 6 * (v - mp.mpf("0.61")) ** 2 - psi(v), v)
            for v in [mp.mpf(i) / 4000 for i in range(0, 8001)])
P("min over [0,2] of RHS-LHS of Lemma psi (grid 1/4000)", (mp.nstr(worst[0], 6), mp.nstr(worst[1], 6)))

# exact polynomial identity for P and the certificate
v = sp.symbols('v')
R = sp.Rational
psb, ell, V0, V1 = R(4843, 5000), R(11881, 10000), R(381, 625), R(3031, 5000)
Ppoly = psb - R(5, 6) * (v - R(61, 100)) ** 2 + v ** 2 - ell * v - V0 - v ** 3 / 36
Qpoly = R(2323, 30000) * v ** 2 - R(28161013, 300000000) * v + R(12825539, 450000000)
P("P - [(2-v)(v-v1)^2/36 + Q] == 0", sp.expand(Ppoly - ((2 - v) * (v - V1) ** 2 / 36 + Qpoly)) == 0)
disc = R(28161013, 300000000) ** 2 - 4 * R(2323, 30000) * R(12825539, 450000000)
P("disc Q", sp.N(disc, 10))
P("min of P on [0,2]", sp.N(min(Ppoly.subs(v, R(i, 1000)) for i in range(0, 2001)), 8))
P("log(1250/381) <= ell", mp.log(mp.mpf(1250) / 381) <= mp.mpf(ell.p) / ell.q)

# ---- Theorem upper: ratio bound
g = lambda x: (1 + mp.exp(-x)) / (1 - mp.exp(-x))
P("e^-2 coth(1/2)", mp.nstr(mp.exp(-2) * g(1), 10))
P("coth(1/2) == g(1)", mp.nstr(mp.coth(mp.mpf(1) / 2) - g(1), 5))

# ---- Remark sharp
h = lambda x: mp.log(g(x))
r = mp.findroot(lambda r: r ** 2 * (1 + r) - (1 - r), 0.5)
vstar = -mp.log(r)
P("r", mp.nstr(r, 12))
P("h(v*) - 2v*", mp.nstr(h(vstar) - 2 * vstar, 5))
phistar_int = -vstar ** 2 + mp.quad(h, [0, vstar])
phistar_closed = pi ** 2 / 4 - mp.log(r) ** 2 + mp.polylog(2, -r) - mp.polylog(2, r)
P("phi* by quadrature", mp.nstr(phistar_int, 25))
P("phi* closed form", mp.nstr(phistar_closed, 25))
P("2 sqrt(phi*)", mp.nstr(2 * mp.sqrt(phistar_closed), 12))
P("e^(2 sqrt(phi*))", mp.nstr(mp.exp(2 * mp.sqrt(phistar_closed)), 30))
kot = mp.exp(2 * mp.sqrt(mp.log(r) ** 2 - mp.polylog(2, -r ** 2) + mp.polylog(2, r ** 2)))
P("Kotesovec closed form exp(2 sqrt(log^2 r - Li2(-r^2) + Li2(r^2)))", mp.nstr(kot, 30))
P("difference of the two closed forms (50 digits)", mp.nstr(kot - mp.exp(2 * mp.sqrt(phistar_closed)), 5))
logK = mp.log(kot)
P("log K", mp.nstr(logK, 12))
P("2 sqrt(psibar) - log K", mp.nstr(2 * mp.sqrt(psib) - logK, 6))
P("2pi/3 - log K", mp.nstr(2 * pi / 3 - logK, 6))
# is the max of -v^2 + int h really at v*? check derivative sign and value nearby
P("phi(v*±0.01) < phi*", [(-(vstar + d) ** 2 + mp.quad(h, [0, vstar + d])) < phistar_int for d in (-0.01, 0.01)])

# ---- Section 1: n >= 1e5 ratio > e^19 (Section 5 form and Corollary form)
def gap_sec5(Y):
    return gam * Y - mp.log(403) - mp.log(beta + mp.mpf("1.958") * (5 + Y / 20))


def gap_cor(n):
    Y = mp.sqrt(n)
    return a * Y - mp.log(403) - mp.log(mp.mpf("2.42") + mp.mpf("1.96") * n ** mp.mpf(0.25)) - mp.mpf("1.9684") * Y


P("Sec5-form gap at n=1e5", mp.nstr(gap_sec5(mp.sqrt(10 ** 5)), 8))
P("Sec5-form gap at n=1e4", mp.nstr(gap_sec5(mp.mpf(100)), 8))
P("Corollary-form gap at n=1e5", mp.nstr(gap_cor(mp.mpf(10) ** 5), 8))
P("Corollary-form gap at n=1e4", mp.nstr(gap_cor(mp.mpf(10) ** 4), 8))
P("d/dY Sec5 gap >0 at Y=100", mp.diff(gap_sec5, 100) > 0)


# ---- Section 8 thresholds: best t
def best_upper_log(n):
    n = mp.mpf(n)
    c = mp.sqrt(6 * pi / 5)
    f = lambda t: n * t + psib / t + mp.log(beta + c / mp.sqrt(t))
    fp = lambda t: n - psib / t ** 2 - (c / 2) * t ** (-mp.mpf(1.5)) / (beta + c / mp.sqrt(t))
    lo, hi = mp.mpf("1e-5"), mp.mpf(1)
    if fp(hi) <= 0:
        return f(hi), hi
    for _ in range(200):
        mid = (lo + hi) / 2
        if fp(mid) > 0:
            hi = mid
        else:
            lo = mid
    t = (lo + hi) / 2
    return f(t), t


def gap_best(n):
    ub, _ = best_upper_log(n)
    return a * mp.sqrt(n) - mp.log(403) - ub


P("best-t gap at n=1e4", mp.nstr(gap_best(10 ** 4), 8))
lo, hi = 9000, 10000
while hi - lo > 1:
    mid = (lo + hi) // 2
    if gap_best(mid) > 0:
        hi = mid
    else:
        lo = mid
P("first n with best-t gap > 0 (bisection)", (hi, mp.nstr(gap_best(hi), 6), mp.nstr(gap_best(hi - 1), 6)))
P("gap at t=123/(125 sqrt n), n=1e4 (exact Thm upper, no 1.958 rounding)",
  mp.nstr(a * 100 - mp.log(403) - (kappa * 100 + mp.log(beta + mp.sqrt(6 * pi / (5 * (mp.mpf(123) / 12500))))), 8))

# ---- Section 3 coefficient claims (exact)
eta = lambda j: Fr(0) if j < 2 else Fr(2 ** (4 * j) - 2 ** (2 * j + 2), 8 * sp.factorial(2 * j))
ellk = lambda k: Fr(3) if k == 2 else Fr(4 ** (k - 2), sp.factorial(2 * k - 4))
rows = []
for k in range(2, 12):
    rhs = 3 * eta(k) + eta(k - 2) / 15
    rows.append((k, str(ellk(k)), str(rhs), rhs >= ellk(k)))
P("Lemma lambda3 coefficients (k, left, right, right>=left)", rows)
P("sinh^4 expansion check", sp.simplify(sp.series(sp.sinh(v) ** 4, v, 0, 14).removeO()
                                         - sum(sp.Rational(eta(j).numerator, eta(j).denominator) * v ** (2 * j)
                                               for j in range(2, 7))) == 0)
w, j = sp.symbols('w j', positive=True)
lhs = 1 / sp.factorial(2 * j + 1) + 1 / (3 * sp.factorial(2 * j - 1)) - 1 / sp.factorial(2 * j)
P("Lemma coth coefficient identity", sp.simplify(sp.combsimp(lhs - 2 * j * (2 * j - 2) / (3 * sp.factorial(2 * j + 1)))) == 0)
x = sp.symbols('x')
Pq = 1 - x / 2 - x ** 2 / 8 - 3 * x ** 3 / 8
P("Lemma sqrt identity", sp.expand(1 - x - Pq ** 2 - x ** 3 * (1 - x) * (9 * x ** 2 + 15 * x + 40) / 64) == 0)
P("(2j)! >= 2*12^(j-1), j=1..10", all(sp.factorial(2 * jj) >= 2 * 12 ** (jj - 1) for jj in range(1, 11)))
P("16^4 > 8!", 16 ** 4 > 40320)
P("4^(k-2) >= 124 iff k>=6", [(k, 4 ** (k - 2) >= 124) for k in range(3, 8)])
P("403 < e^6", 403 < mp.exp(6))
P("13107200 == 50*2^18 == 50*256*1024", (13107200 == 50 * 2 ** 18, 13107200 == 50 * 256 * 1024))

txt = "\n".join(out)
open(__file__.replace("r2_constants.py", "r2_constants_out.txt"), "w", encoding="utf-8").write(txt + "\n")
print(txt)
