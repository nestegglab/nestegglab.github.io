"""Extension: the enforcer as a player.
An enforcer (chief, state, court system) can supply two kinds of enforcement:
  e_S - sanctions on taking from a shared estate (protects sharing; what trust law does for a lineage)
  e_P - protection of private possession, lowering contestability: m_eff = m*(1 - e_P)
It earns revenue from what it can measure and tax: a share tau of privately held, durable wealth
(Scott's 'grain' argument), plus fees f per unit of estate it protects for groups able to pay.
Enforcement costs k per unit. Which does it supply, and to whom?"""
import numpy as np, sim, hiding

def regime_outcome(theta, rho, e_S, e_P, h=1.0, N=11):
    """Share of starting points ending with sharing inside (b<0.05) vs private (b>0.95)."""
    share = priv = 0
    for b0 in np.linspace(0.05,0.95,N):
        for w0 in np.linspace(0.05,0.95,N):
            b, w = b0, w0; P = sim.pi_of(rho)*sim.H
            m = sim.m_of(theta)*(1-e_P); M = m
            for _ in range(3000):
                # within-group advantage with hidden wealth, using contestability reduced by e_P
                s = 1 - h*theta
                rCC, rCB, rBC, rBB = hiding.payoffs(m, s)
                d0 = ((1-b)*rBC + b*rBB) - ((1-b)*rCC + b*rCB)
                dB = d0 - sim.lam*w*w*P - e_S
                dK = -0.5*(P*(1-b)*(1-M) + sim.C*(1+M)) + (1-w)*sim.C
                b = min(max(b + 0.1*b*(1-b)*dB, 1e-9), 1-1e-9)
                w = min(max(w - 0.1*w*(1-w)*dK, 1e-9), 1-1e-9)
            share += b < 0.05; priv += b > 0.95
    return share/N/N, priv/N/N

def enforcer_choice(theta, rho, tau=0.3, fee=0.0, k=0.2, levels_S=(-1.0,-0.5,0.0,0.5,1.0), levels_P=(0.0,0.5,1.0), N=9):
    """Enforcer picks (e_S, e_P) to maximise revenue minus cost; wealth per group normalised to 1,
    with durable (taxable) share theta."""
    best = None
    for eS in levels_S:          # negative e_S: the enforcer favours takers (household title, household taxation)
        for eP in levels_P:
            sh, pr = regime_outcome(theta, rho, eS, eP, N=N)
            revenue = tau*theta*pr + fee*sh          # tax on private durable holdings; fees for protected estates
            cost = k*(abs(eS) + eP)
            val = revenue - cost
            if best is None or val > best[0]: best = (val, eS, eP, sh, pr)
    return best

if __name__ == '__main__':
    print('theta fee | chosen e_S e_P | sharing inside / private')
    for theta in [0.3, 0.6, 0.9]:
        for fee in [0.0, 0.6]:
            v, eS, eP, sh, pr = enforcer_choice(theta, 0.5, fee=fee)
            print(f'{theta} {fee} | {eS} {eP} | {sh:.2f} / {pr:.2f}')
