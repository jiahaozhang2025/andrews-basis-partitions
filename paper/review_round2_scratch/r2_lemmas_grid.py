"""Round-2 referee: grid checks of Lemmas 3.2-3.5 and 5.3 at 40 digits, and Landen's identity
(which shows that the closed form for phi* in Remark 5.4 equals Kotesovec's)."""
import mpmath as mp

mp.mp.dps = 40
out = []
grid = [mp.mpf(10) ** (mp.mpf(k) / 50) for k in range(-200, 100)]  # u from 1e-4 to ~100


def lam1(u):
    y = mp.exp(-u)
    return y / (1 - y) ** 2


def lam3(u):
    y = mp.exp(-u)
    return y * (1 + 4 * y + y * y) / (1 - y) ** 4


m32 = min(min(lam1(u) - (1 / u ** 2 - mp.mpf(1) / 12), 1 / u ** 2 - lam1(u)) for u in grid)
m33 = min(6 / u ** 4 + mp.mpf(1) / 120 - lam3(u) for u in grid)
m33b = min(6 / u ** 4 - lam3(u) for u in grid if u >= 16)
g = lambda v: (1 + mp.exp(-v)) / (1 - mp.exp(-v))
m34 = min(min(2 / v + v / 6 - g(v), mp.log(2) - mp.log(v) + v ** 2 / 12 - mp.log(g(v))) for v in grid)
m35 = min(mp.sqrt(1 - x) - (1 - x / 2 - x ** 2 / 8 - 3 * x ** 3 / 8) for x in [mp.mpf(i) / 1000 for i in range(1001)])
out.append(f"Lemma 3.2 min slack on grid: {mp.nstr(m32, 5)}")
out.append(f"Lemma 3.3 min slack (first part): {mp.nstr(m33, 5)}; (u>=16): {mp.nstr(m33b, 5)}")
out.append(f"Lemma 3.4 min slack: {mp.nstr(m34, 5)}")
out.append(f"Lemma 3.5 min slack on [0,1]: {mp.nstr(m35, 5)}")

# Landen: chi2((1-x)/(1+x)) + chi2(x) = pi^2/8 + (1/2) log x log((1+x)/(1-x))
chi2 = lambda x: (mp.polylog(2, x) - mp.polylog(2, -x)) / 2
res = max(abs(chi2((1 - x) / (1 + x)) + chi2(x) - mp.pi ** 2 / 8 - mp.log(x) * mp.log((1 + x) / (1 - x)) / 2)
          for x in [mp.mpf(i) / 20 for i in range(1, 20)])
out.append(f"Landen identity max residual on x=0.05..0.95: {mp.nstr(res, 5)}")
r = mp.findroot(lambda r: r ** 2 * (1 + r) - (1 - r), 0.5)
out.append(f"(1-r)/(1+r) - r^2 at the root: {mp.nstr((1 - r) / (1 + r) - r ** 2, 5)}")
phi_paper = mp.pi ** 2 / 4 - mp.log(r) ** 2 + mp.polylog(2, -r) - mp.polylog(2, r)
phi_kot = mp.log(r) ** 2 - mp.polylog(2, -r ** 2) + mp.polylog(2, r ** 2)
out.append(f"phi*(paper) - phi*(Kotesovec): {mp.nstr(phi_paper - phi_kot, 5)}")

txt = "\n".join(out)
open(__file__.replace("r2_lemmas_grid.py", "r2_lemmas_grid_out.txt"), "w", encoding="utf-8").write(txt + "\n")
print(txt)
