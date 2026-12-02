"""Extension: durable wealth can be hidden, so peer punishment fails more often as theta rises.
A Civic detects a Bourgeois's refusal to share with probability s = 1 - h*theta.
A third party (trustee, courts) adds a sanction e on taking, whatever peers detect."""
import numpy as np, sim

def payoffs(m, s):
    v, c = sim.v, sim.c
    pHH, pHD, pDH, pDD = (v-c)/2, v, 0.0, v/2
    rCC = 2*pDD
    # Civic vs Bourgeois: Civic plays H only when it detects the Bourgeois (prob s)
    rCB = (s*((1-m)*pHD + m*pHH) + (1-s)*((1-m)*pDD + m*pDH)) + (s*pHH + (1-s)*pDH)
    rBC = (s*pHH + (1-s)*pHD) + (s*((1-m)*pDH + m*pHH) + (1-s)*((1-m)*pDD + m*pHD))
    rBB = ((1-m)*pHD + m*pHH) + ((1-m)*pDH + m*pHH)
    return rCC, rCB, rBC, rBB

def dB0(b, theta, h):
    m = sim.m_of(theta); s = 1 - h*theta
    rCC, rCB, rBC, rBB = payoffs(m, s)
    return ((1-b)*rBC + b*rBB) - ((1-b)*rCC + b*rCB)

def run(b0, w0, theta, rho, h, e, eta=0.1, T=6000):
    b, w = b0, w0; P = sim.pi_of(rho)*sim.H; M = sim.m_of(theta)
    for _ in range(T):
        dB = dB0(b, theta, h) - sim.lam*w*w*P - e
        dK = -0.5*(P*(1-b)*(1-M) + sim.C*(1+M)) + (1-w)*sim.C
        b = min(max(b + eta*b*(1-b)*dB, 1e-9), 1-1e-9)
        w = min(max(w - eta*w*(1-w)*dK, 1e-9), 1-1e-9)
    return b, w

def regimes(theta, rho, h, e, N=15):
    out = dict(band=0, parochial=0, network=0, closed=0, other=0)
    for b0 in np.linspace(0.02,0.98,N):
        for w0 in np.linspace(0.02,0.98,N):
            b, w = run(b0, w0, theta, rho, h, e)
            key = ('band' if w>0.95 else 'parochial' if w<0.05 else 'other') if b<0.05 else \
                  ('network' if w>0.95 else 'closed' if w<0.05 else 'other') if b>0.95 else 'other'
            out[key] += 1
    return {k: round(v/N/N,2) for k,v in out.items()}

if __name__ == '__main__':
    # check: h=0, e=0 reproduces the base model
    import sim as base
    assert abs(dB0(0.3,0.4,0) - (-0.5*(base.v*(1-base.m_of(0.4))+base.c*(1+base.m_of(0.4))) + 0.3*base.c)) < 1e-12
    print('base model reproduced when h=0')
    for theta in [0.0, 0.5, 0.9, 0.99]:
        print('theta', theta, 'dB at b=0 (no insurance, no enforcement), h=1:', round(dB0(0,theta,1.0),3))
    print('\ntheta=0.99, rho=0.9, hiding h=1: regime shares by third-party sanction e')
    for e in [0.0, 0.5, 1.0, 2.0]:
        print('e =', e, regimes(0.99, 0.9, 1.0, e))
    print('\ntheta=0.0, rho=0.0, hiding h=1 (forager setting):', regimes(0.0, 0.0, 1.0, 0.0))
