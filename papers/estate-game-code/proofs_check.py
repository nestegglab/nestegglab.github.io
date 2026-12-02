"""Numerical checks of the analytical results in the model section."""
import numpy as np, itertools, sim
from sim import dB, dK, run

# 1. Corner stability conditions across a parameter sweep
viol = 0; net_stable = []
for theta, rho in itertools.product(np.linspace(0,0.99,12), np.linspace(0,0.99,12)):
    assert dB(0,1,theta,rho) < 0 and dK(0,1,theta,rho) < 0     # band-dynasty always stable
    assert dB(1,0,theta,rho) > 0 and dK(1,0,theta,rho) > 0     # closed property always stable
    assert dB(0,0,theta,rho) < 0 and dK(0,0,theta,rho) > 0     # parochial estate stable (pi*H < C)
    pred = sim.lam*sim.pi_of(rho)*sim.H < 0.5*(1-sim.m_of(theta))*(sim.c-sim.v)
    actual = dB(1,1,theta,rho) > 0 and dK(1,1,theta,rho) < 0
    viol += pred != actual
    net_stable.append((round(theta,2), round(rho,2), actual))
print('corner conditions hold; propertied-network condition mismatches:', viol)
print('propertied network stable at (theta,rho):', [x[:2] for x in net_stable if x[2]][:6], '...')

# 2. Monotone comparative statics: basins nested as theta (or rho) rises
def basin_set(theta, rho, N=17):
    s = set()
    for i,b0 in enumerate(np.linspace(0.02,0.98,N)):
        for j,w0 in enumerate(np.linspace(0.02,0.98,N)):
            b,w = run(b0,w0,theta,rho,eta=0.05,T=12000)
            if b<0.05 and w>0.95: s.add((i,j))
    return s
prev = None
for theta in [0.0,0.3,0.6,0.9]:
    s = basin_set(theta, 0.5)
    if prev is not None: print(f'theta={theta}: BDE basin {len(s)} points, nested in previous: {s <= prev}')
    else: print(f'theta={theta}: BDE basin {len(s)} points')
    prev = s
prev = None
for rho in [0.0,0.3,0.6,0.9]:
    s = basin_set(0.5, rho)
    if prev is not None: print(f'rho={rho}: BDE basin {len(s)} points, nested in previous: {s <= prev}')
    else: print(f'rho={rho}: BDE basin {len(s)} points')
    prev = s
