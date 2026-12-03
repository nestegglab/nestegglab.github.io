"""Calibration exercise for the forager side, using Borgerhoff Mulder et al. (2009, Table 2)."""
from math import sqrt, erf
from statistics import NormalDist
N = NormalDist()
data = {  # system: (material beta, overall beta, overall Gini)
    'hunter-gatherer': (0.17, 0.19, 0.25),
    'horticultural':   (0.09, 0.18, 0.27),
    'pastoral':        (0.67, 0.43, 0.42),
    'agricultural':    (0.55, 0.36, 0.48)}
gini_from_sigma = lambda s: 2*N.cdf(s/sqrt(2)) - 1          # lognormal Gini
sigma_from_gini = lambda g: sqrt(2)*N.inv_cdf((g+1)/2)

# 1. Estate share implied by beta = s_E*beta_E + (1-s_E)*beta_P, with beta_E = 0 (open membership)
beta_P = (0.67+0.55)/2      # transmission of private material wealth where it dominates
print(f'beta_P = {beta_P:.2f} (mean material beta, pastoral and agricultural)')
for k,(bm,b,g) in data.items():
    print(f'{k:16s} implied share held through an open estate s_E = {1-b/beta_P:.2f}')

# 2. Stationary inequality: var(log w) = sigma_l^2/(1-beta^2); lognormal Gini
s_hg = sigma_from_gini(0.25); sigma_l = s_hg*sqrt(1-0.19**2)
print(f'\nshock s.d. calibrated to foragers (Gini 0.25, beta 0.19): sigma_lambda = {sigma_l:.3f}')
for k,(bm,b,g) in data.items():
    pred = gini_from_sigma(sigma_l/sqrt(1-b**2))
    need = sigma_from_gini(g)*sqrt(1-b**2)
    print(f'{k:16s} beta {b:.2f}  predicted Gini {pred:.2f}  observed {g:.2f}  shock s.d. needed {need:.3f} ({need/sigma_l:.2f}x foragers)')

# 3. Regime-dependent shocks: the shared estate also pools shocks.
# A household's wealth shock is pooled over k households on the share s_E held through the estate:
#   sigma_lambda(s_E) = sigma_0 * sqrt((1 - s_E) + s_E / k)
# One parameter per system, s_E (backed out from beta above), now drives BOTH transmission and shock size.
print('\nRegime-dependent shocks (pooling through the estate), sigma_0 calibrated to foragers')
for k in [float('inf'), 10, 5]:
    sE = {kk: 1 - b/beta_P for kk,(bm,b,g) in data.items()}
    pool = lambda s: (1-s) + (0 if k==float('inf') else s/k)
    sigma0 = sigma_l / sqrt(pool(sE['hunter-gatherer']))
    row = []
    for kk,(bm,b,g) in data.items():
        sl = sigma0*sqrt(pool(sE[kk]))
        row.append(f'{kk}: {gini_from_sigma(sl/sqrt(1-b**2)):.2f} (obs {g:.2f})')
    print(f'  pooling over k={k}: ' + '; '.join(row))
# share of the observed Gini rise (from foragers) explained, k = inf
sE = {kk: 1 - b/beta_P for kk,(bm,b,g) in data.items()}
sigma0 = sigma_l/sqrt(1-sE['hunter-gatherer'])
for kk in ['pastoral','agricultural']:
    bm,b,g = data[kk]
    p_trans = gini_from_sigma(sigma_l/sqrt(1-b**2))
    p_both  = gini_from_sigma(sigma0*sqrt(1-sE[kk])/sqrt(1-b**2))
    print(f'{kk}: rise in Gini from foragers explained by transmission alone {(p_trans-0.25)/(g-0.25):.0%}, '
          f'by transmission plus pooling {(p_both-0.25)/(g-0.25):.0%}')

# 4. Returns that rise with wealth (Bowles and Fochesato: land-limited technology, proto-states).
# If richer households earn higher returns, log wealth follows w' = (beta + gamma) w + shock.
# How large must gamma be, on top of transmission and pooling, to match the observed Gini?
from scipy.optimize import brentq
print('\nReturns rising with wealth needed to close the remaining gap (with pooling, k large)')
for kk in ['horticultural','pastoral','agricultural']:
    bm,b,g = data[kk]
    sl = sigma0*sqrt(1-sE[kk])
    gam = brentq(lambda x: gini_from_sigma(sl/sqrt(1-(b+x)**2)) - g, -b+0.001, 0.98-b)
    print(f'{kk}: gamma = {gam:.2f}  (effective persistence {b+gam:.2f} vs measured transmission {b:.2f})')
