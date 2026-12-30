# Smallest n >= 1e4 from which the paper's two bounds (best t) alone give p3/B >= 9/8.
import mpmath as mp
mp.mp.dps = 30
a = mp.mpf(103)/50; pb = mp.mpf(4843)/5000; beta = mp.mpf(1707)/707
def logUB(n):
    f = lambda t: n*t + pb/t + mp.log(beta + mp.sqrt(6*mp.pi/(5*t)))
    t0 = min(mp.mpf(1), mp.sqrt(pb/n)); lo, hi = t0/3, min(mp.mpf(1), 3*t0)
    for _ in range(100):
        m1 = lo + (hi-lo)*0.382; m2 = lo + (hi-lo)*0.618
        if f(m1) < f(m2): hi = m2
        else: lo = m1
    return f((lo+hi)/2)
gap = lambda n: a*mp.sqrt(n) - mp.log(403) - logUB(n)
L = mp.log(mp.mpf(9)/8)
n = 10000
while gap(n) < L: n += 1
print("log(9/8) =", mp.nstr(L, 6), "; bounds give ratio >= 9/8 from n =", n, "; gap(1e4) =", mp.nstr(gap(10000), 6))
