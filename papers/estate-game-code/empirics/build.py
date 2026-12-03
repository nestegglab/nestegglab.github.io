"""Build the analysis dataset from D-PLACE (SCCS, Ethnographic Atlas) and Glottolog families.
D-PLACE data: CC BY-NC 4.0 (Kirby et al. 2016, PLoS ONE; D-PLACE CLDF datasets)."""
import pandas as pd, numpy as np
D = '/home/claude/bde/data/'
def long(ds):
    d = pd.read_csv(f'{D}dplace-dataset-{ds}/cldf/data.csv', dtype=str)
    c = pd.read_csv(f'{D}dplace-dataset-{ds}/cldf/codes.csv', dtype=str)[['ID','ord']]
    d = d.merge(c, left_on='Code_ID', right_on='ID', how='left', suffixes=('','_c'))
    d['val'] = pd.to_numeric(d['ord'].fillna(d['Value']), errors='coerce')
    return d.pivot_table(index='Soc_ID', columns='Var_ID', values='val', aggfunc='first')
fam = pd.read_csv(D+'glotto_languages.csv', dtype=str)[['Glottocode','Family_ID','Level','Macroarea']]
def socs(ds):
    s = pd.read_csv(f'{D}dplace-dataset-{ds}/cldf/societies.csv', dtype=str)[['ID','Name','Latitude','Longitude','Glottocode','xd_id','region']]
    s = s.merge(fam, on='Glottocode', how='left')
    s['family'] = s['Family_ID'].fillna(s['Glottocode'])          # isolates: their own family
    return s.set_index('ID')

def clean(x, valid): return x.where(x.isin(valid))

# ---- Ethnographic Atlas (large N) ----
ea = socs('ea').join(long('ea'))
E = pd.DataFrame(index=ea.index)
E[['name','family','region','lat','lon','xd']] = ea[['Name','family','region','Latitude','Longitude','xd_id']]
E['settled']   = (clean(ea.EA030, range(1,9)) >= 5).astype(float).where(ea.EA030.isin(range(1,9)))
E['agri']      = clean(ea.EA028, range(1,7))              # 1 none .. 6 intensive irrigated
E['intensive'] = (E.agri >= 5).astype(float).where(E.agri.notna())
E['hier']      = clean(ea.EA033, range(1,6))              # levels above local community
E['state']     = (E.hier >= 3).astype(float).where(E.hier.notna())
land = clean(ea.EA074, range(1,8))
E['land_inherited'] = (land >= 2).astype(float).where(land.notna())
E['land_lineage']   = land.isin([2,3,6]).astype(float).where(land >= 2)   # to matrilineal/patrilineal heirs, not children
E['wealth_dist']    = (clean(ea.EA066, range(1,6)) >= 2).astype(float).where(ea.EA066.isin(range(1,6)))
E['hered_slavery']  = (clean(ea.EA070, range(1,5)) == 4).astype(float).where(ea.EA070.isin(range(1,5)))
E.to_csv('ea_analysis.csv')

# ---- SCCS (rich variables, N = 186) ----
sc = socs('sccs').join(long('sccs'))
S = pd.DataFrame(index=sc.index)
S[['name','family','region','lat','lon','xd']] = sc[['Name','family','region','Latitude','Longitude','xd_id']]
st = clean(sc.SCCS20, range(1,6))
S['storage']        = (st >= 2).astype(float).where(st.notna())
S['storage_shared'] = st.isin([3,4]).astype(float).where(st >= 2)          # communal or political-agent stores
sh = clean(sc.SCCS1718, range(1,7))
S['share_scope']    = sh                                                      # 1 nuclear .. 6 groups within the unit
S['share_beyond_kin'] = (sh >= 4).astype(float).where(sh.notna())
S['share_between']  = (sh == 6).astype(float).where(sh.notna())
S['private_prop']   = (clean(sc.SCCS704, [1,2]) == 2).astype(float).where(sc.SCCS704.isin([1,2]))
f = sc.SCCS1683.replace({6:4}); S['famine'] = clean(f, [1,2,3,4])
S['disaster']       = clean(sc.SCCS1684, [1,2,3,4])
S['trade_food']     = (clean(sc.SCCS1, [1,2,3,4,5,7]) >= 4).astype(float).where(sc.SCCS1.isin([1,2,3,4,5,7]))
S['ext_war']        = clean(sc.SCCS1650, range(1,18))
h = sc.SCCS1772.where(sc.SCCS1772.isin([10,20,30,31,32,40,41,42]))
S['hostility']      = (h // 10)
S['stratified']     = (clean(sc.SCCS158, range(1,6)) >= 2).astype(float).where(sc.SCCS158.isin(range(1,6)))
# bring EA hierarchy / settlement onto SCCS through the shared xd_id
eax = E.reset_index().drop_duplicates('xd').set_index('xd')[['hier','state','settled','agri','intensive','land_lineage']]
S = S.join(eax, on='xd')
S.to_csv('sccs_analysis.csv')
for n,df in [('EA',E),('SCCS',S)]:
    print(n, len(df), 'societies,', df.family.nunique(), 'language families')
    print(df.drop(columns=['name','family','region','lat','lon','xd']).notna().sum().to_string())
