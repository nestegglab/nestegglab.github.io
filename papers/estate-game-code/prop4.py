"""Proposition 4: closed-form private-property advantage when wealth can be hidden, and the
sanction thresholds that make sharing stable (b=0) and private property unstable (b=1)."""
import sympy as sp
v, c, m, s, b = sp.symbols('v c m s b', real=True)
pHH, pHD, pDH, pDD = (v-c)/2, v, 0, v/2
rCC = 2*pDD
rCB = (s*((1-m)*pHD + m*pHH) + (1-s)*((1-m)*pDD + m*pDH)) + (s*pHH + (1-s)*pDH)
rBC = (s*pHH + (1-s)*pHD) + (s*((1-m)*pDH + m*pHH) + (1-s)*((1-m)*pDD + m*pHD))
rBB = ((1-m)*pHD + m*pHH) + ((1-m)*pDH + m*pHH)
D0 = sp.simplify(rBC - rCC)        # advantage of Bourgeois at b = 0
D1 = sp.simplify(rBB - rCB)        # advantage of Bourgeois at b = 1
print('Delta_B^0(b=0) =', sp.factor(sp.expand(D0)))
print('Delta_B^0(b=1) =', sp.factor(sp.expand(D1)))
# check s=1 reproduces Bowles-Choi
print('s=1, b=0:', sp.simplify(D0.subs(s,1) - (-(v*(1-m)+c*(1+m))/2)))
print('s=1, b=1:', sp.simplify(D1.subs(s,1) - (-(v*(1-m)+c*(1+m))/2 + c)))
print('dD0/ds =', sp.simplify(sp.diff(D0, s)))
print('dD1/ds =', sp.simplify(sp.diff(D1, s)))

# numerical check against hiding.py and the simulated flip at e = 0.5
import numpy as np, sim, hiding
f0 = sp.lambdify((v,c,m,s), D0); f1 = sp.lambdify((v,c,m,s), D1)
for th in [0.0,0.5,0.8,0.9,0.99]:
    mm = sim.m_of(th); ss = 1-th
    assert abs(f0(sim.v,sim.c,mm,ss) - hiding.dB0(0,th,1.0)) < 1e-12
    assert abs(f1(sim.v,sim.c,mm,ss) - hiding.dB0(1,th,1.0)) < 1e-12
th, rho = 0.99, 0.9; mm, ss = sim.m_of(th), 1-th; P = sim.pi_of(rho)*sim.H
print('theta=0.99, rho=0.9: sharing stable iff e >', round(f0(sim.v,sim.c,mm,ss)-sim.lam*P,3),'(omega=1) to',
      round(f0(sim.v,sim.c,mm,ss),3),'(omega=0); private unstable iff e >', round(f1(sim.v,sim.c,mm,ss)-sim.lam*P,3),'to', round(f1(sim.v,sim.c,mm,ss),3))
# durability at which peer enforcement alone fails (h=1, no insurance): solve D0 = 0
from scipy.optimize import brentq
thhat = brentq(lambda t: f0(sim.v,sim.c,sim.m_of(t),1-t), 0.01, 0.999)
print('peer enforcement alone fails above theta =', round(thhat,3))
