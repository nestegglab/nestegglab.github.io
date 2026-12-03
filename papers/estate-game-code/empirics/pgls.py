"""Draft 0.4 empirics: (a) a proxy for uncorrelated shocks: how different a society's environment
is from its neighbours'; (b) phylogenetic GLS using the Glottolog classification, with Pagel's
lambda estimated by maximum likelihood. D-PLACE and Glottolog data; D-PLACE is CC BY-NC 4.0."""
import pandas as pd, numpy as np, warnings
from scipy.optimize import minimize_scalar
from scipy import stats
warnings.filterwarnings('ignore')
D = '/home/claude/bde/data/'   # where the D-PLACE and Glottolog files were downloaded

# ---------- lineage paths from Glottolog ----------
gv = pd.read_csv(D+'glotto_values.csv', dtype=str, usecols=['Language_ID','Parameter_ID','Value'])
path = gv[gv.Parameter_ID=='classification'].set_index('Language_ID').Value.str.split('/').to_dict()
def lineage(g):
    if not isinstance(g, str): return None
    return path.get(g, []) + [g]
def phylo_matrix(glottos):
    L = [lineage(g) for g in glottos]; n = len(L); A = np.eye(n)
    for i in range(n):
        for j in range(i+1, n):
            if L[i] is None or L[j] is None or L[i][0] != L[j][0]: continue
            k = 0
            for a, b in zip(L[i], L[j]):
                if a != b: break
                k += 1
            A[i,j] = A[j,i] = min(0.99, k / max(len(L[i]), len(L[j])))
    return A

def pgls(df, y, xs):
    d = df[[y]+xs+['glotto']].dropna()
    X = np.column_stack([np.ones(len(d))] + [d[x].values.astype(float) for x in xs]); Y = d[y].values.astype(float)
    A = phylo_matrix(d.glotto.tolist()); n = len(Y)
    def negll(lam):
        V = lam*A + (1-lam)*np.eye(n); Vi = np.linalg.inv(V)
        b = np.linalg.solve(X.T@Vi@X, X.T@Vi@Y); r = Y - X@b; s2 = r@Vi@r/n
        return 0.5*(n*np.log(s2) + np.linalg.slogdet(V)[1])
    lam = minimize_scalar(negll, bounds=(0,0.999), method='bounded').x
    V = lam*A + (1-lam)*np.eye(n); Vi = np.linalg.inv(V)
    XtVi = X.T@Vi; b = np.linalg.solve(XtVi@X, XtVi@Y); r = Y - X@b
    s2 = r@Vi@r/(n-X.shape[1]); se = np.sqrt(np.diag(s2*np.linalg.inv(XtVi@X)))
    p = 2*stats.t.sf(np.abs(b/se), n-X.shape[1])
    return n, lam, dict(zip(xs, zip(b[1:], se[1:], p[1:])))

# ---------- environment and neighbours ----------
dd = pd.read_csv(D+'dplace-cldf/cldf/data.csv', dtype=str, usecols=['Soc_ID','Var_ID','Value'])
env = ['AnnualMeanTemperature','MonthlyMeanPrecipitation','MonthlyMeanNetPrimaryProduction','PrecipitationContingency','PrecipitationPredictability']
Ev = dd[dd.Var_ID.isin(env)].assign(Value=lambda t: pd.to_numeric(t.Value, errors='coerce')).pivot_table(index='Soc_ID', columns='Var_ID', values='Value')
soc = pd.read_csv(D+'dplace-cldf/cldf/societies.csv', dtype=str).set_index('ID')
allsoc = soc[['Latitude','Longitude','Glottocode','xd_id']].astype({'Latitude':float,'Longitude':float}).join(Ev).dropna(subset=env)
allsoc = allsoc.drop_duplicates('xd_id')                     # one record per culture across datasets
Z = allsoc[env[:4]].copy(); Z['MonthlyMeanPrecipitation'] = np.log1p(Z.MonthlyMeanPrecipitation); Z = (Z - Z.mean())/Z.std()
lat, lon = np.radians(allsoc.Latitude.values), np.radians(allsoc.Longitude.values)
def neighbour_dissim(radius_km=500):
    out = np.full(len(allsoc), np.nan); zz = Z.values
    for i in range(len(allsoc)):
        dl = lon - lon[i]; a = np.sin((lat-lat[i])/2)**2 + np.cos(lat)*np.cos(lat[i])*np.sin(dl/2)**2
        km = 6371*2*np.arcsin(np.sqrt(np.clip(a,0,1))); nb = (km < radius_km) & (km > 0)
        if nb.sum() >= 2: out[i] = np.sqrt(((zz[nb]-zz[i])**2).sum(1)).mean()
    return out
allsoc['env_dissim'] = neighbour_dissim()
allsoc['unpredictable'] = 1 - allsoc.PrecipitationPredictability
byxd = allsoc.set_index('xd_id')[['env_dissim','unpredictable']]

def load(name, ds):
    df = pd.read_csv(name, index_col=0)
    df['glotto'] = soc.loc[df.index, 'Glottocode'].values
    return df.join(byxd, on='xd')
S, E = load('sccs_analysis.csv','sccs'), load('ea_analysis.csv','ea')
for c in ['env_dissim','unpredictable']:
    S[c+'_z'] = (S[c]-S[c].mean())/S[c].std(); E[c+'_z'] = (E[c]-E[c].mean())/E[c].std()

rows = []
def run(df, label, y, xs, show):
    n, lam, res = pgls(df, y, xs)
    for t in show:
        b, se, p = res[t]; rows.append(dict(test=label, outcome=y, term=t, n=n, pagel_lambda=round(lam,2), coef=round(b,3), se=round(se,3), p=round(p,3)))
# Test 1 re-run with phylogenetic GLS
run(E, 'T1 durability', 'land_inherited', ['settled','intensive'], ['settled','intensive'])
run(E, 'T1 durability', 'wealth_dist', ['settled','intensive'], ['settled','intensive'])
run(S, 'T1 durability', 'stratified', ['storage','settled'], ['storage'])
run(S, 'T1 durability', 'private_prop', ['storage','settled'], ['storage'])
# Test 2 with the new proxy: environments unlike the neighbours' = less correlated shocks = more openness predicted
for y in ['trade_food','share_between','share_scope','ext_war','hostility']:
    run(S, 'T2 uncorrelated shocks', y, ['env_dissim_z','unpredictable_z','storage'], ['env_dissim_z','unpredictable_z'])
# Test 3
S['storage_x_state'] = S.storage*S.state; E['intensive_x_state'] = E.intensive*E.state
run(E, 'T3 enforcer', 'land_lineage', ['intensive','state','intensive_x_state','settled'], ['intensive_x_state','state'])
run(S[S.storage==1], 'T3 enforcer', 'storage_shared', ['state','settled'], ['state'])
R = pd.DataFrame(rows); pd.set_option('display.width', 200); print(R.to_string(index=False)); R.to_csv('results_pgls.csv', index=False)
print('societies with neighbour proxy: SCCS', int(S.env_dissim.notna().sum()), ' EA', int(E.env_dissim.notna().sum()))
