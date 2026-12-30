"""Independent checks of the analytic lemmas and constants of paper.tex (referee round 1).
Written from scratch; does not import check_numbers.py."""
import math
from fractions import Fraction as Fr
import sympy as sp
import mpmath as mp

mp.mp.dps = 40
out = []
def rep(*a):
    s = " ".join(str(x) for x in a)
    print(s); out.append(s)

v, x, w, u = sp.symbols('v x w u', real=True)

# ---- Lemma 3.1 (lambda1): (2j)! >= 2*12^(j-1)
rep("L3.1 (2j)!>=2*12^(j-1) j=1..40:", all(math.factorial(2*j) >= 2*12**(j-1) for j in range(1, 41)))

# ---- eq (lambda-c) identities
y = sp.symbols('y', positive=True)
c = (1/y + y)/2 - 1
rep("(1-y)^2/y - 2c:", sp.simplify((1-y)**2/y - 2*c))
rep("(1+4y+y^2)/y - (2c+6):", sp.simplify((1+4*y+y**2)/y - (2*c+6)))
rep("Lambda3 closed form check:", sp.simplify(y*(1+4*y+y**2)/(1-y)**4 - (c+3)/(2*c**2)))
# Lambda3 series check
rep("sum d^3 y^d series:", sp.simplify(sp.series(y*(1+4*y+y**2)/(1-y)**4, y, 0, 8).removeO()
                                    - sum(d**3*y**d for d in range(1, 8))))

# ---- Lemma 3.2 (lambda3): coefficients
def cj(j):
    if j < 2: return Fr(0)
    return Fr(2**(4*j) - 2**(2*j+2), 8*math.factorial(2*j))
def lk(k):
    if k < 2: return Fr(0)
    if k == 2: return Fr(3)
    return Fr(4**(k-2), math.factorial(2*k-4))
rep("L3.2 RHS coeff k=2..5:", [3*cj(k)+cj(k-2)/15 for k in range(2, 6)], " LHS:", [lk(k) for k in range(2, 6)])
rep("L3.2 all coeffs nonneg k<200:", all(3*cj(k)+cj(k-2)/15 >= lk(k) for k in range(0, 200)))
# direct series verification of sinh^4 expansion and of LHS expansion
V = sp.symbols('V')
s4 = sp.series(sp.sinh(V)**4, V, 0, 20).removeO()
rep("sinh^4 coeffs match c_j:", all(sp.Rational(s4.coeff(V, 2*j)) == sp.Rational(cj(j).numerator, cj(j).denominator) for j in range(0, 10)))
lhs = sp.series(V**4*(sp.cosh(2*V)+2), V, 0, 20).removeO()
rep("LHS coeffs match l_k:", all(sp.Rational(lhs.coeff(V, 2*k)) == sp.Rational(lk(k).numerator, lk(k).denominator) for k in range(0, 10)))
# Lambda3 identity in v=u/2
uu = sp.symbols('uu', positive=True)
yy = sp.exp(-uu)
L3 = yy*(1+4*yy+yy**2)/(1-yy)**4
vv = uu/2
rep("Lambda3=(cosh2v+2)/(8 sinh^4 v) numeric:", [mp.nstr(float(L3.subs(uu, t)) - float(((sp.cosh(2*vv)+2)/(8*sp.sinh(vv)**4)).subs(uu, t)), 5) for t in (0.3, 1.7, 5.0)])
# numeric check of Lemma 3.2 both parts on a grid
def Lam3(t):
    t = mp.mpf(t); yv = mp.e**(-t); return yv*(1+4*yv+yv**2)/(1-yv)**4
worst = min(6/mp.mpf(t)**4 + mp.mpf(1)/120 - Lam3(t) for t in [mp.mpf(i)/100 for i in range(1, 3001)])
rep("L3.2 part1 grid min slack:", mp.nstr(worst, 6))
worst2 = min(6/mp.mpf(t)**4 - Lam3(t) for t in [16 + mp.mpf(i)/10 for i in range(0, 500)])
rep("L3.2 part2 grid min slack (u>=16):", mp.nstr(worst2, 6))
rep("16^4 vs 8!:", 16**4, math.factorial(8))
# Lemma 3.1 numeric
def Lam1(t):
    t = mp.mpf(t); yv = mp.e**(-t); return yv/(1-yv)**2
rep("L3.1 grid min slacks:", mp.nstr(min(Lam1(t) - (1/mp.mpf(t)**2 - mp.mpf(1)/12) for t in [mp.mpf(i)/100 for i in range(1, 2000)]), 6),
    mp.nstr(min(1/mp.mpf(t)**2 - Lam1(t) for t in [mp.mpf(i)/100 for i in range(1, 2000)]), 6))

# ---- Lemma 3.3 (coth)
j = sp.symbols('j', positive=True, integer=True)
expr = 1/sp.factorial(2*j+1) + 1/(3*sp.factorial(2*j-1)) - 1/sp.factorial(2*j)
rep("L3.3 coefficient identity:", sp.simplify(sp.combsimp(expr - 2*j*(2*j-2)/(3*sp.factorial(2*j+1)))))
ser = sp.series((1+w**2/3)*sp.sinh(w) - w*sp.cosh(w), w, 0, 16).removeO()
rep("L3.3 series coeffs:", [ser.coeff(w, 2*k+1) for k in range(0, 7)])
rep("L3.3 check vs formula:", all(ser.coeff(w, 2*k+1) == (sp.Rational(2*k*(2*k-2), 3)/sp.factorial(2*k+1) if k >= 1 else 0) for k in range(0, 7)))
g = lambda t: (1+mp.e**(-t))/(1-mp.e**(-t))
rep("L3.3 grid g<=2/v+v/6 min slack:", mp.nstr(min(2/t + t/6 - g(t) for t in [mp.mpf(i)/100 for i in range(1, 2000)]), 6))

# ---- Lemma 3.4 (sqrt)
P = 1 - x/2 - x**2/8 - 3*x**3/8
rep("L3.4 identity:", sp.expand(1 - x - P**2 - x**3*(1-x)*(9*x**2+15*x+40)/64))
rep("L3.4 grid min slack:", min(math.sqrt(1-t) - (1 - t/2 - t*t/8 - 3*t**3/8) for t in [i/10000 for i in range(0, 10001)]))

# ---- Lemma 3.5 (gauss): brute-force numerical test
import random
random.seed(1)
worst = 1e9
for _ in range(20000):
    b = 10**random.uniform(-4, 1); cc = random.uniform(0, 200); L = random.randint(0, 400)
    S = sum(math.exp(-b*(r-cc)**2) for r in range(L))
    worst = min(worst, 1 + math.sqrt(math.pi/b) - S)
rep("L3.5 random test min slack:", worst)

# ---- Section 4 constants
a = mp.mpf(103)/50; s0 = mp.mpf(103)/10000; mu = mp.mpf(283)/100; C = mp.pi**2/9; U = 16; e = mp.e
rep("s0 = a/(2*100):", s0 == a/200)
def Phi_terms(s):
    s = mp.mpf(s)
    t1 = 2*s/(3*mu) + s*(mu+s)/12
    t3 = mp.factorial(8)*mp.mpf(4)**8/a**16*(mu+s)*(a**2/4+s**2)*(1+s)**2*s**5
    t45 = mp.pi**2*s/a**2 + U*(U+s)*(2*U+s)*s**2/(720*a**2)
    t6 = 60/(e*a**4)*(625*mp.pi**2*s**2/256 + (mp.mpf(5)/4*U)*(mp.mpf(5)/4*U+s)*(mp.mpf(5)/2*U+s)*s**3/720)
    return t1, t3, t45, t6
t = Phi_terms(s0)
rep("Phi terms at s0:", [mp.nstr(z, 10) for z in t], " Phi:", mp.nstr(sum(t), 10))
rep("C - a^2/4:", mp.nstr(C - a**2/4, 10), " margin:", mp.nstr(C - a**2/4 - sum(t), 6))
rep("Lean bounds: t1<=0.0048644", t[0] <= mp.mpf('0.0048644'), " t3<=1e-5", t[1] <= mp.mpf('1e-5'),
    " t45<=0.024241", t[2] <= mp.mpf('0.024241'), " t6<=0.0031632", t[3] <= mp.mpf('0.0031632'))
rep("0.0048644+0.00001+0.024241+0.0031632 =", Fr('0.0048644')+Fr('0.00001')+Fr('0.024241')+Fr('0.0031632'))
rep("pi^2/9 with pi>3.141592 minus 0.0322786 minus a^2/4:", mp.nstr(mp.mpf('3.141592')**2/9 - mp.mpf('0.0322786') - a**2/4, 8))
# symbolic verification of the bullets: with n = a^2/(4 s^2), M in [mu/s, mu/s+1]
s, A, Mm, n, E = sp.symbols('s A M n E', positive=True)
nn = A**2/(4*s**2)
M2p = lambda sig: sp.pi**2/sig**4 + (U/sig)*(U/sig+1)*(2*U/sig+1)/720
b3 = sp.simplify(s**2*(s/(4*nn))*M2p(s) - (sp.pi**2*s/A**2 + U*(U+s)*(2*U+s)*s**2/(720*A**2)))
b4 = sp.simplify(s**2*(3*s/(4*nn**2))*(5/(E*s))*M2p(sp.Rational(4, 5)*s)
                 - 60/(E*A**4)*(625*sp.pi**2*s**2/256 + 20*(20+s)*(40+s)*s**3/720))
b2 = sp.simplify(s**2*(sp.Symbol('mu')/s+1)*(nn+1)*(1+1/s)**2*40320*(4*s/A**2)**8
                 - (sp.Symbol('mu')+s)*(A**2/4+s**2)*(1+s)**2*s**5*40320*4**8/A**16)
b1 = sp.simplify(s**2*2/(3*s**2)*(sp.pi**2/6 - 1/Mm) - (sp.pi**2/9 - sp.Rational(2, 3)/Mm))
rep("bullets residuals (should be 0):", b1, b2, b3, b4)
rep("(5/4)U, (5/2)U:", sp.Rational(5, 4)*16, sp.Rational(5, 2)*16)
rep("M<=n: mu s0 + s0^2 <= a^2/4:", mu*s0 + s0**2 <= a**2/4)
rep("403 < e^6:", 403 < mp.e**6, mp.nstr(mp.e**6, 8))
rep("2 sqrt(C) = 2pi/3:", mp.nstr(2*mp.sqrt(C), 10), " a < :", a < 2*mp.sqrt(C))

# ---- Section 5
F = lambda t: t*mp.log(2) - t*mp.log(t) + t + t**3/36
psi = lambda t: -t**2 + F(t)
vmax = mp.findroot(lambda t: mp.diff(psi, t), 0.6)
rep("max psi:", mp.nstr(psi(vmax), 12), "at", mp.nstr(vmax, 10), " psibar - max:", mp.nstr(mp.mpf(4843)/5000 - psi(vmax), 6))
rep("381/625 =", 381/625)
rep("log(1250/381) =", mp.nstr(mp.log(mp.mpf(1250)/381), 12), " ell - log:", mp.nstr(mp.mpf(11881)/10000 - mp.log(mp.mpf(1250)/381), 6))
# Taylor degree needed in Lean: Real.sum_le_exp_of_nonneg x n : sum_{i<n} x^i/i! <= exp x
ell = Fr(11881, 10000)
for N in (11, 12, 13, 14):
    sN = sum(ell**i / math.factorial(i) for i in range(N))
    rep(f"sum_{{i<{N}}} ell^i/i! >= 1250/381 ?", sN >= Fr(1250, 381), float(sN - Fr(1250, 381)))
# psi identity
v0 = sp.Rational(381, 625); l = sp.Rational(11881, 10000); pb = sp.Rational(4843, 5000); c1 = sp.Rational(3031, 5000)
Pv = pb - sp.Rational(5, 6)*(v - sp.Rational(61, 100))**2 + v**2 - l*v - v0 - v**3/36
Q = sp.Rational(2323, 30000)*v**2 - sp.Rational(28161013, 300000000)*v + sp.Rational(12825539, 450000000)
rep("L5.3 identity residual:", sp.expand(Pv - (2-v)*(v-c1)**2/36 - Q))
qa, qb, qc = sp.Rational(2323, 30000), -sp.Rational(28161013, 300000000), sp.Rational(12825539, 450000000)
disc = qb**2 - 4*qa*qc
rep("Q disc:", disc, float(disc), " min Q:", float(qc - qb**2/(4*qa)))
rep("c1 = 6062/10000:", c1 == sp.Rational(6062, 10000))
worst = min(mp.mpf(4843)/5000 - mp.mpf(5)/6*(t - mp.mpf(61)/100)**2 - psi(t) for t in [mp.mpf(i)/5000 for i in range(1, 10001)])
rep("psi bound grid min slack on (0,2]:", mp.nstr(worst, 6))
# where would psi bound fail beyond 2?
for vv_ in (2.0, 2.2, 2.5, 3.0):
    rep("  slack at v=", vv_, mp.nstr(mp.mpf(4843)/5000 - mp.mpf(5)/6*(vv_ - mp.mpf(61)/100)**2 - psi(mp.mpf(vv_)), 6))
rho = mp.e**-2*mp.coth(mp.mpf(1)/2)
rep("e^-2 coth(1/2):", mp.nstr(rho, 10), " g(1):", mp.nstr(g(1), 10))
rep("beta:", Fr(1)+Fr(1000, 707), float(Fr(1707, 707)))
rep("2 sqrt(psibar):", mp.nstr(2*mp.sqrt(mp.mpf(4843)/5000), 12))
# phi* via quadrature, independent of the dilog closed form
h = lambda t: mp.log((1+mp.e**(-t))/(1-mp.e**(-t)))
Ih = lambda V: mp.quad(h, [0, V])
phi = lambda V: -V**2 + Ih(V)
vs = mp.findroot(lambda t: h(t) - 2*t, 0.6)
phis = phi(vs)
rep("phi* =", mp.nstr(phis, 15), "at v*=", mp.nstr(vs, 12), " 2sqrt(phi*) =", mp.nstr(2*mp.sqrt(phis), 15))
rep("log(7.1578741) =", mp.nstr(mp.log(mp.mpf('7.1578741')), 12), "; exp(2sqrt(phi*)) =", mp.nstr(mp.e**(2*mp.sqrt(phis)), 15))
rep("2sqrt(psibar) - 2sqrt(phi*):", mp.nstr(2*mp.sqrt(mp.mpf(4843)/5000) - 2*mp.sqrt(phis), 6))
rep("2pi/3 - 2sqrt(phi*):", mp.nstr(2*mp.pi/3 - 2*mp.sqrt(phis), 8))

# ---- Section 6
cF = Fr(123, 125) + Fr(4843, 5000)*Fr(125, 123)
rep("c =", cF, float(cF), " gamma =", Fr(103, 50) - cF, float(Fr(103, 50) - cF))
gam = mp.mpf(11273)/123000
rep("e^(100 gamma) =", mp.nstr(mp.e**(100*gam), 10))
rep("sqrt(50pi/41) =", mp.nstr(mp.sqrt(50*mp.pi/41), 10), "; 6*125/(5*123) =", Fr(6*125, 5*123))
lin1_100 = 403*(Fr(1707, 707) + Fr(1958, 1000)*10)
rep("403(beta+1.958*10) =", float(lin1_100), " slope1 =", float(Fr(403)*Fr(1958, 1000)/20), " slope2 =", float(9400*(Fr(103, 50)-cF)))
# abstract bound
rep("abstract: 2.42>=beta", 2.42 >= float(Fr(1707, 707)), " 1.96>=sqrt(50pi/41)", 1.96 >= float(mp.sqrt(50*mp.pi/41)), " 1.9684>=c", 1.9684 >= float(cF))
rep("abstract consistency at y=100: e^{(2.06-1.9684)*100} =", mp.nstr(mp.e**(mp.mpf('0.0916')*100), 8), " vs 403(2.42+19.6) =", 403*(2.42+19.6))
# kernel constants
rep("51200*256 =", 51200*256, " 103^2 =", 103**2, " 1024^2 =", 1024**2, " 103*1024*100 =", 103*1024*100)
rep("isprime(2147483629):", sp.isprime(2147483629), " prevprime(2^31):", sp.prevprime(2**31))

with open("analytic_out.txt", "w") as f:
    f.write("\n".join(out) + "\n")
