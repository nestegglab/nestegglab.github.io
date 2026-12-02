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
