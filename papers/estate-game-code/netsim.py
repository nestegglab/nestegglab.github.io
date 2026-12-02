"""Heterogeneous groups on a ring: does a 'hearth' of closed-property groups at a rich,
high-durability site spread to its neighbours?"""
import numpy as np, sim

def A(theta): m = sim.m_of(theta); return 0.5*(sim.v*(1-m)+sim.c*(1+m))

def simulate(theta_base, rho, mu, G=40, hearth=4, theta_hearth=0.95, eta=0.1, T=6000):
    theta = np.full(G, theta_base); theta[:hearth] = theta_hearth
    b = np.full(G, 0.02); o = np.full(G, 0.98)
    b[:hearth], o[:hearth] = 0.98, 0.02
    P = sim.pi_of(rho)*sim.H
    left, right = np.roll(np.arange(G),1), np.roll(np.arange(G),-1)
    for _ in range(T):
        oN = 0.5*(o[left]+o[right])
        dB = -A(theta) + b*sim.c - sim.lam*o*oN*P
        M = sim.m_of(theta)
        dK = -0.5*(P*(1-b)*(1-M) + sim.C*(1+M)) + (1-oN)*sim.C
        b = np.clip(b + eta*b*(1-b)*dB, 1e-9, 1-1e-9)
        o = np.clip(o - eta*o*(1-o)*dK, 1e-9, 1-1e-9)
        # migration / cultural mixing between neighbouring groups
        b = (1-mu)*b + mu*0.5*(b[left]+b[right])
        o = (1-mu)*o + mu*0.5*(o[left]+o[right])
    rest = slice(hearth, G)
    bde = np.mean((b[rest]<0.05)&(o[rest]>0.95))
    closed = np.mean((b[rest]>0.95)&(o[rest]<0.05))
    return round(bde,2), round(closed,2), round(1-bde-closed,2)

if __name__ == '__main__':
    print('Share of the 36 non-hearth groups ending in each regime (band-dynasty, closed property, other)')
    for mu in [0.0, 0.05, 0.15]:
        for theta_base in [0.0, 0.4, 0.7, 0.9]:
            for rho in [0.0, 0.8]:
                print(f'mu={mu:4}  theta={theta_base:3}  rho={rho:3}  ->', simulate(theta_base, rho, mu))

# ---- Spread by demography: durable private assets support larger populations ----
def W(b, theta):
    """Mean within-group payoff from the Bowles-Choi game (eqs. 1a-1d)."""
    v, c, m = sim.v, sim.c, sim.m_of(theta)
    pHH, pHD, pDH, pDD = (v-c)/2, v, 0.0, v/2
    rCC = 2*pDD
    rCB = ((1-m)*pHD + m*pHH) + pHH
    rBC = pHH + ((1-m)*pDH + m*pHH)
    rBB = ((1-m)*pHD + m*pHH) + ((1-m)*pDH + m*pHH)
    return (1-b)*((1-b)*rCC + b*rCB) + b*((1-b)*rBC + b*rBB)

def simulate_spread(theta_base, rho, kappa, G=40, hearth=4, theta_hearth=0.95, gamma=0.02,
                    eta=0.1, T=6000, seed=0):
    rng = np.random.default_rng(seed)
    theta = np.full(G, theta_base); theta[:hearth] = theta_hearth
    b = np.full(G, 0.02); o = np.full(G, 0.98); b[:hearth], o[:hearth] = 0.98, 0.02
    P = sim.pi_of(rho)*sim.H
    L, R = np.roll(np.arange(G),1), np.roll(np.arange(G),-1)
    for _ in range(T):
        oN = 0.5*(o[L]+o[R])
        dB = -A(theta) + b*sim.c - sim.lam*o*oN*P
        M = sim.m_of(theta)
        dK = -0.5*(P*(1-b)*(1-M) + sim.C*(1+M)) + (1-oN)*sim.C
        b = np.clip(b + eta*b*(1-b)*dB, 1e-9, 1-1e-9)
        o = np.clip(o - eta*o*(1-o)*dK, 1e-9, 1-1e-9)
        # population density: payoff (incl. insurance to sharers) times the extra people durable
        # private assets can support (kappa*theta*b)
        dens = (W(b,theta) + sim.lam*(1-b)*o*oN*P) * (1 + kappa*theta*b)
        for g in rng.permutation(G):
            for h in (L[g], R[g]):
                gap = dens[g]-dens[h]
                if gap > 0 and rng.random() < gamma*gap:
                    b[h], o[h] = b[g], o[g]          # colonist group carries its institutions
    rest = slice(hearth, G)
    return float(np.mean(b[rest]>0.95)), float(np.mean((b[rest]>0.95)&(o[rest]<0.05)))

def spread_condition(theta_hearth, theta_base, rho, kappa):
    """Closed hearth out-grows a band-dynasty neighbour iff its density is higher."""
    P = sim.pi_of(rho)*sim.H
    closed = W(1,theta_hearth)*(1+kappa*theta_hearth)
    band = W(0,theta_base) + 0.5*sim.lam*P   # a band next to a closed group gets half its insurance
    return closed > band

