# Remark 5.x: phi* by quadrature vs the closed form in OEIS A376841 (Kotesovec), and the saddle point r.
import mpmath as mp
mp.mp.dps = 40
h = lambda t: mp.log((1+mp.e**(-t))/(1-mp.e**(-t)))
vs = mp.findroot(lambda t: h(t) - 2*t, 0.6)
phis = -vs**2 + mp.quad(h, [0, vs])
r = mp.findroot(lambda t: t**2*(1+t) - (1-t), 0.5)
closed = mp.log(r)**2 - mp.polylog(2, -r**2) + mp.polylog(2, r**2)
print("v* =", mp.nstr(vs, 25), " e^{-v*} =", mp.nstr(mp.e**(-vs), 25), " r =", mp.nstr(r, 25))
print("phi* (quad) =", mp.nstr(phis, 30))
print("closed form =", mp.nstr(closed, 30))
print("d = exp(2 sqrt phi*) =", mp.nstr(mp.e**(2*mp.sqrt(phis)), 30), " (OEIS A376841: 7.1578741786143524880205...)")
