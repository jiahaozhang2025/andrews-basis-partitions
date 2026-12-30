"""Independent exact computations for the referee report (round 1).
p3 by direct DP over allowed parts; B by the delta-vector product; brute force of the definition
of basis partitions for small n.  Does not import any project code."""
import math
import sys
from fractions import Fraction as Fr
import mpmath as mp

mp.mp.dps = 30
N = 10000
out = []
def rep(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True); out.append(s)

# ---- p3 exact by DP
p3 = [0]*(N+1); p3[0] = 1
for k in range(1, N+1):
    if k % 3:
        for i in range(k, N+1):
            p3[i] += p3[i-k]
rep("p3[0..12]:", p3[:13])

# ---- p3 with parts <= 1000
q = [0]*(N+1); q[0] = 1
for k in range(1, 1001):
    if k % 3:
        for i in range(k, N+1):
            q[i] += q[i-k]

# ---- B exact: B = sum_d q^{d^2} prod_{k<=d} (1+q^k)/(1-q^k)
B = [0]*(N+1)
P = [0]*(N+1); P[0] = 1  # product for d = 0
d = 0
while d*d <= N:
    if d > 0:
        # multiply P by 1/(1-q^d): prefix sums with stride d
        for i in range(d, N+1):
            P[i] += P[i-d]
        # multiply by (1+q^d)
        for i in range(N, d-1, -1):
            P[i] += P[i-d]
    for i in range(0, N+1-d*d):
        B[i+d*d] += P[i]
    d += 1
rep("B[0..12]:", B[:13])

# ---- brute force basis partitions from the definition, n <= NB
NB = 32
def partitions(n, maxp=None):
    if maxp is None: maxp = n
    if n == 0:
        yield ()
        return
    for f in range(min(n, maxp), 0, -1):
        for rest in partitions(n-f, f):
            yield (f,) + rest
def rank_vector(p):
    d = sum(1 for i, x in enumerate(p) if x >= i+1)
    conj = [sum(1 for x in p if x >= j+1) for j in range(d)]
    return tuple(p[k] - conj[k] for k in range(d))
minsize = {}
allp = []
for m in range(NB+1):
    for p in partitions(m):
        rv = rank_vector(p)
        allp.append((m, rv))
        if rv not in minsize: minsize[rv] = m
Bb = [0]*(NB+1)
for m, rv in allp:
    if minsize[rv] == m: Bb[m] += 1
# uniqueness: each rank vector has exactly one partition of minimal size
cnt = {}
for m, rv in allp:
    if minsize[rv] == m: cnt[rv] = cnt.get(rv, 0) + 1
rep("brute-force B(n), n<=%d, equals GF:" % NB, Bb == B[:NB+1], " unique minimiser per rank vector:", all(c == 1 for c in cnt.values()))
# Note: rank vectors whose minimal size exceeds NB are not seen; those of size <= NB are complete.

# ---- (C1)
rep("C1 equality n<=3:", all(p3[n] == B[n] for n in range(4)), [ (p3[n], B[n]) for n in range(4)])
rep("C1 strict 4<=n<1e4:", all(p3[n] > B[n] for n in range(4, N)))
rep("C1 with parts<=1000:", all(q[n] == B[n] for n in range(4)), all(q[n] > B[n] for n in range(4, N)))
rep("q == p3 for m<=1000:", q[:1001] == p3[:1001], " q < p3 at 1001:", q[1001] < p3[1001])
diff = [p3[n]-B[n] for n in range(0, 36)]
rep("p3-B, n=0..35:", diff)
rep("p3(35)-B(35) =", p3[35]-B[35], "(Andrews: 1247)")
rep("n with p3-B == 1:", [n for n in range(4, N) if p3[n]-B[n] == 1])
rmin = min((Fr(p3[n], B[n]), n) for n in range(4, N))
rep("min ratio p3/B for 4<=n<1e4:", rmin)
rep("ratios n=4..12:", [str(Fr(p3[n], B[n])) for n in range(4, 13)])
# monotonic growth of ratio?
lr = [mp.log(p3[n]) - mp.log(B[n]) for n in range(1, N)]
nonmono = [n for n in range(8, N-1) if lr[n] < lr[n-1]]  # lr index n -> n+1
rep("number of n in [9,1e4) with log ratio decreasing vs n-1:", len(nonmono), nonmono[:10])
rep("log(p3/B) at 9999:", mp.nstr(mp.log(p3[9999]) - mp.log(B[9999]), 8), " 0.126*sqrt(9999)=", 0.126*math.sqrt(9999))
rep("log(p3/B) at 10000:", mp.nstr(mp.log(p3[10000]) - mp.log(B[10000]), 8))

# ---- (C2)
a = mp.mpf(103)/50
marg = [(mp.log(403*p3[m]) - a*mp.sqrt(m), m) for m in range(N)]
mn = min(marg)
rep("C2 min margin:", mp.nstr(mn[0], 8), "at m =", mn[1])
marg2 = min((mp.log(403*q[m]) - a*mp.sqrt(m), m) for m in range(N))
rep("C2 (parts<=1000) min margin:", mp.nstr(marg2[0], 8), "at m =", marg2[1])
rep("C2 at m = 10000 (not needed):", mp.nstr(mp.log(403*p3[10000]) - a*100, 8))
# Theorem 1.2 sanity beyond: margins m up to 1e4 above
# ---- Theorem 1.3 sanity: B(n) <= bound for n <= 1e4 at optimal t (coarse)
pb = mp.mpf(4843)/5000; beta = mp.mpf(1707)/707
def logUB(n):
    f = lambda t: n*t + pb/t + mp.log(beta + mp.sqrt(6*mp.pi/(5*t)))
    if n == 0:
        return f(mp.mpf(1))
    t0 = min(mp.mpf(1), mp.sqrt(pb/n))
    # minimise on (0,1] by golden section around t0
    lo, hi = t0/3, min(mp.mpf(1), 3*t0)
    for _ in range(120):
        m1 = lo + (hi-lo)*0.382; m2 = lo + (hi-lo)*0.618
        if f(m1) < f(m2): hi = m2
        else: lo = m1
    return f((lo+hi)/2)
bad = [n for n in list(range(0, 200)) + list(range(200, N+1, 97)) if mp.log(B[n]) > logUB(n)]
rep("Thm 1.3 violated at sampled n:", bad)
rep("Thm 1.3 slack log at n=1e4:", mp.nstr(logUB(10000) - mp.log(B[10000]), 6), " at n=100:", mp.nstr(logUB(100) - mp.log(B[100]), 6))
# thresholds: first n where a sqrt n - log 403 > log UB(n)
def gap(n): return a*mp.sqrt(n) - mp.log(403) - logUB(n)
lo, hi = 5000, 10000
rep("gap(5000), gap(9800), gap(9826), gap(9825), gap(1e4):", [mp.nstr(gap(x), 6) for x in (5000, 9800, 9826, 9825, 10000)])
first = None
for n in range(9700, 9900):
    if gap(n) > 0:
        first = n; break
rep("first n in [9700,9900) with gap>0:", first)
# check gap>0 for n in [first, 2e4] sampled
rep("gap negative in [first,30000] sampled:", [n for n in range(first, 30000, 37) if gap(n) <= 0][:5])
# with t fixed as in section 6
c = mp.mpf(242107)/123000
def gap6(n):
    y = mp.sqrt(n); return a*y - mp.log(403) - c*y - mp.log(beta + mp.sqrt(50*mp.pi*y/41))
rep("Section-6 choice gap at 1e4:", mp.nstr(gap6(10000), 6))

# ---- direct check of the induction step and of X >= n at n = 1e4, 2e4, 4e4
def sigma3_list(M):
    s = [0]*(M+1)
    for dd in range(1, M+1):
        if dd % 3:
            for k in range(dd, M+1, dd):
                s[k] += dd
    return s
NN = 40000
sg = sigma3_list(NN)
for n in (10000, 20000, 40000):
    sn = mp.sqrt(n); s = a/(2*sn)
    W = mp.fsum(sg[k]*mp.e**(-s*k) for k in range(1, n+1))
    M2 = mp.fsum(sg[k]*k**2*mp.e**(-s*k) for k in range(1, n+1))
    M3 = mp.fsum(sg[k]*k**3*mp.e**(-s*k) for k in range(1, n+1))
    X = W - s/(4*n)*M2 - 3*s/(4*n**2)*M3
    rhs = mp.fsum(sg[k]*mp.e**(a*mp.sqrt(n-k) - a*sn) for k in range(1, n+1))
    rep(f"n={n}: X/n = {mp.nstr(X/n, 8)}, s^2(X-n) = {mp.nstr(s**2*(X-n), 6)}, step ratio RHS/(n e^(a sqrt n)) = {mp.nstr(rhs/n, 8)}")
    # Lemma W and M bounds actual
    M = int(mp.ceil(mp.mpf(283)/100/s))
    T = (n+1)*(1+1/s)**2*mp.e**(-s*n)
    Wlb = 2/(3*s**2)*(mp.pi**2/6 - mp.mpf(1)/M) - M/mp.mpf(12) - M*T
    M2p = lambda sig: mp.pi**2/sig**4 + (16/sig)*(16/sig+1)*(32/sig+1)/720
    rep(f"   W={mp.nstr(W,10)} >= Wlb={mp.nstr(Wlb,10)}: {W >= Wlb}; M2={mp.nstr(M2,8)} <= {mp.nstr(M2p(s),8)}: {M2 <= M2p(s)}; M3 <= 5/(es)M2+(4s/5): {M3 <= 5/(mp.e*s)*M2p(4*s/5)}")

with open("combinatorial_out.txt", "w") as f:
    f.write("\n".join(out) + "\n")
