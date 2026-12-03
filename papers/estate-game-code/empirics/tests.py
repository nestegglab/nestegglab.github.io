"""Three tests of the estate game on cross-cultural data.
Linear probability / OLS models; standard errors clustered by language family (Galton's problem).
'FE' = language-family fixed effects (families with >= 2 societies); 'region' = D-PLACE region fixed effects."""
import pandas as pd, numpy as np, statsmodels.formula.api as smf, warnings
warnings.filterwarnings('ignore')
E = pd.read_csv('ea_analysis.csv', index_col=0); S = pd.read_csv('sccs_analysis.csv', index_col=0)
rows = []
def fit(df, y, x, label, fe=None, test=None):
    cols = [y] + [v.strip() for v in x.replace('*','+').split('+')] + ['family','region']
    d = df[cols].dropna()
    if fe == 'family':
        keep = d.family.map(d.family.value_counts()) >= 2; d = d[keep]
    f = f'{y} ~ {x}' + (' + C(family)' if fe=='family' else ' + C(region)' if fe=='region' else '')
    m = smf.ols(f, d).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(d.family)[0]})
    term = test or x.split('+')[0].strip()
    rows.append(dict(test=label, outcome=y, term=term, controls=fe or 'none', n=int(m.nobs),
                     families=d.family.nunique(), coef=m.params[term], se=m.bse[term], p=m.pvalues[term]))
for fe in [None, 'region', 'family']:
    # Test 1: durability -> privatisation, inheritance, inequality
    fit(E, 'land_inherited', 'settled + intensive', 'T1 durability (EA)', fe, 'settled')
    fit(E, 'land_inherited', 'settled + intensive', 'T1 durability (EA)', fe, 'intensive')
    fit(E, 'wealth_dist', 'settled + intensive', 'T1 durability (EA)', fe, 'settled')
    fit(E, 'hered_slavery', 'settled + intensive', 'T1 durability (EA)', fe, 'settled')
    fit(S, 'private_prop', 'storage + settled', 'T1 durability (SCCS)', fe, 'storage')
    fit(S, 'share_beyond_kin', 'storage + settled', 'T1 durability (SCCS)', fe, 'storage')
    fit(S, 'stratified', 'storage + settled', 'T1 durability (SCCS)', fe, 'storage')
    # Test 2: shared (correlated) shocks -> less openness between groups
    fit(S, 'share_between', 'famine + storage', 'T2 shocks (SCCS)', fe, 'famine')
    fit(S, 'trade_food', 'famine + storage', 'T2 shocks (SCCS)', fe, 'famine')
    fit(S, 'ext_war', 'famine + storage', 'T2 shocks (SCCS)', fe, 'famine')
    fit(S, 'hostility', 'famine + storage', 'T2 shocks (SCCS)', fe, 'famine')
    fit(S, 'ext_war', 'disaster + storage', 'T2 shocks (SCCS)', fe, 'disaster')
    # Test 3: with durable wealth, sharing survives where there is an enforcer above the village
    fit(S[S.storage==1], 'storage_shared', 'state + settled', 'T3 enforcement (SCCS, storing societies)', fe, 'state')
    fit(S, 'share_beyond_kin', 'storage * state', 'T3 enforcement (SCCS)', fe, 'storage:state')
    fit(E, 'land_lineage', 'intensive * state + settled', 'T3 enforcement (EA)', fe, 'intensive:state')
R = pd.DataFrame(rows); R['stars'] = np.select([R.p<.01, R.p<.05, R.p<.1], ['***','**','*'], '')
pd.set_option('display.width', 200)
print(R.assign(coef=R.coef.round(3), se=R.se.round(3), p=R.p.round(3)).to_string(index=False))
R.to_csv('results.csv', index=False)
