"""The steward as a motivated professional with two tasks.
custody a (observable; liability l for shortfall) and coordination c (unobservable; no liability).
Steward's objective:  mu*(R*a + K*c) + l*a - a^2/(2*sa) - c^2/(2*sc) - g*a*c
  mu = professional norm (weight on the family's benefit), sa, sc = trained skill in each task,
  g > 0 = the two tasks compete for the steward's time.
Closed form (needs 1/sc > g^2*sa):
  c* = [mu*K - g*sa*(mu*R + l)] / (1/sc - g^2*sa),   a* = sa*(mu*R + l - g*c*)
Link to the estate game: coordination makes good standing worth kappa*c to each member, so sharing
inside survives iff  e + kappa*c > D0(theta) - lam*w^2*pi*H   (Proposition 4 with soft power added)."""
import numpy as np, sim, hiding
def choice(mu=1.0, l=0.0, sa=1.0, sc=1.0, R=1.0, K=1.0, g=0.4):
    den = 1/sc - g*g*sa; assert den > 0
    c = max(0.0, (mu*K - g*sa*(mu*R + l))/den); a = max(0.0, sa*(mu*R + l - g*c))
    return a, c
def needed(theta, rho=0.5, e=0.0, w=0.0, kappa=1.0, h=1.0):
    return max(0.0, (hiding.dB0(0, theta, h) - e - sim.lam*w*w*sim.pi_of(rho)*sim.H)/kappa)
if __name__ == '__main__':
    fb = choice()
    print('family optimum (mu=1, no liability): custody %.2f, coordination %.2f' % fb)
    print('\nprofessional norm mu | liability l | custody skill sa | coordination skill sc -> custody, coordination')
    for mu, l, sa, sc in [(1,0,1,1),(1,0.5,1,1),(1,1,1,1),(0.7,0,1,1),(1,0,2,1),(1,0,1,0.5),(1,0.5,2,0.5),(0.7,0.5,2,0.5)]:
        a, c = choice(mu, l, sa, sc); print(f'  {mu:3} | {l:3} | {sa:3} | {sc:3} -> {a:.2f}, {c:.2f}')
    print('\ncoordination needed to hold a shared estate with no outside sanction (closed estate, w=0):')
    for th in [0.5, 0.72, 0.8, 0.9, 0.99]:
        print(f'  theta={th}: c needed = {needed(th):.2f}; with a court sanction e=0.3: {needed(th, e=0.3):.2f}')
    for label, args in [('fully motivated, no liability', (1,0,1,1)), ('liability on custody l=0.5', (1,0.5,1,1)),
                        ('+ trained mainly in custody (sa=2, sc=0.5)', (1,0.5,2,0.5))]:
        c = choice(*args)[1]
        ths = [t for t in np.linspace(0.5,0.99,50) if needed(t) <= c]
        print(f'{label}: coordination {c:.2f} -> estate holds without courts up to theta = {max(ths) if ths else float("nan"):.2f}')
