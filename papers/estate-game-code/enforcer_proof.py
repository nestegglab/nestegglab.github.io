"""Proposition 5: the enforcer's choice in closed form, checked against simulation.
Delta_B(b) = D0 + b*(D1 - D0) - lam*w^2*P - e is linear in b, so its sign at b=0 and b=1
(for every w in [0,1]) fixes the inside outcome globally.
  protect   (sharing the only outcome):  e >  p = max(D0, D1)            cost k*max(0, p)
  dismantle (private the only outcome):  e <  min(D0, D1) - lam*P        cost k*d, d = max(0, lam*P - min(D0, D1))
Revenue: tau*theta if private, fee if sharing. Protect beats dismantle iff fee - tau*theta > k*(p_cost - d)."""
import numpy as np, sim, hiding, enforcer
def thresholds(theta, rho, h=1.0):
    D0, D1 = hiding.dB0(0, theta, h), hiding.dB0(1, theta, h); P = sim.pi_of(rho)*sim.H
    p = max(0.0, D0, D1); d = max(0.0, sim.lam*P - min(D0, D1))
    return D0, D1, p, d
if __name__ == '__main__':
    tau, k = 0.3, 0.2
    print('theta | D0     D1    | sanction to protect p | subsidy to dismantle d | fee above which it protects rather than dismantles')
    for theta in [0.0, 0.3, 0.6, 0.72, 0.9, 0.99]:
        D0, D1, p, d = thresholds(theta, 0.5)
        print(f'{theta:5} | {D0:6.2f} {D1:6.2f} | {p:5.2f} | {d:5.2f} | {tau*theta + k*(p-d):5.2f}')
    # simulation check at theta = 0.9: just above/below each threshold
    D0, D1, p, d = thresholds(0.9, 0.5)
    for e in [p+0.02, p-0.1, -d-0.02, -d+0.1]:
        sh, pr = enforcer.regime_outcome(0.9, 0.5, e, 0.0, N=9)
        print(f'theta=0.9, e_S={e:+.2f}: sharing {sh:.2f}, private {pr:.2f}')
