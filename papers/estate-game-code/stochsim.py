"""Stochastic version: finite groups, logit (idiosyncratic) choice at both levels, as in
Bowles and Choi's section VI. Reports the long-run share of time spent in each regime."""
import numpy as np, sim

def A(theta): m = sim.m_of(theta); return 0.5*(sim.v*(1-m)+sim.c*(1+m))

def run(theta, rho, n=8, G=8, phi=2.5, T=200_000, seed=0, p_group=0.25, start='band', e=0.0):
    rng = np.random.default_rng(seed)
    k = np.zeros(G, int) if start=='band' else np.full(G, n)   # Bourgeois per group
    o = np.ones(G, int)  if start=='band' else np.zeros(G, int) # 1 = open group
    P = sim.pi_of(rho)*sim.H; M = sim.m_of(theta); a = A(theta)
    counts = {'band-dynasty':0, 'parochial estate':0, 'propertied network':0, 'closed property':0, 'mixed':0}
    for t in range(T):
        b = k/n
        open_share_others = (o.sum()-o)/(G-1)
        # one member per group revises
        dB = -a + b*sim.c - sim.lam*o*open_share_others*P - e   # e: sanction on taking enforced by a third party (trustee, courts)
        pB = 1/(1+np.exp(-phi*dB))
        is_B = rng.random(G) < k/n                    # the reviser's current strategy
        new_B = rng.random(G) < pB
        k = k - is_B + new_B
        # occasionally one group revises its openness
        if rng.random() < p_group:
            g = rng.integers(G)
            dK = -0.5*(P*(1-b[g])*(1-M) + sim.C*(1+M)) + (1-open_share_others[g])*sim.C
            o[g] = int(rng.random() < 1/(1+np.exp(phi*dK)))
        bm, om = k.mean()/n, o.mean()
        if   bm < 0.25 and om > 0.75: counts['band-dynasty'] += 1
        elif bm < 0.25 and om < 0.25: counts['parochial estate'] += 1
        elif bm > 0.75 and om > 0.75: counts['propertied network'] += 1
        elif bm > 0.75 and om < 0.25: counts['closed property'] += 1
        else: counts['mixed'] += 1
    return {kk: round(vv/T,3) for kk,vv in counts.items()}

if __name__ == '__main__':
    for theta in [0.0, 0.5, 0.9]:
        for rho in [0.0, 0.8]:
            print(theta, rho, run(theta, rho))
