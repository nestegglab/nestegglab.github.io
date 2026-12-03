# The Estate Game: simulation code

Code behind the model section of Nest Egg Lab Working Paper 4, "The Estate Game: Visibility, Custody and the Band–Dynasty Equilibrium" (research in progress). Python 3 with NumPy; `prop4.py` also uses SymPy and SciPy.

| File | What it does |
|---|---|
| `sim.py` | The two-level model: Bowles and Choi's Civic–Bourgeois game inside groups, and the same game between groups over open or closed estates. Basin shares by estate durability θ and shock correlation ρ. |
| `proofs_check.py` | Numerical checks of Propositions 1–3: corner stability conditions, and nested basins as θ and ρ rise. |
| `prop4.py` | Proposition 4 in closed form (SymPy): the sanction thresholds when wealth can be hidden, checked against `hiding.py`. |
| `radius.py` | Ellison's radius–coradius test for the band–dynasty regime, with uniform mistakes. |
| `radius_logit.py` | The same test with payoff-weighted (logit) mistakes. |
| `enforcer.py` | The enforcer as a revenue-seeking player choosing what to enforce. |
| `enforcer_proof.py` | Proposition 5: the enforcer's thresholds in closed form, checked against simulation. |
| `steward.py` | The steward as a motivated professional with two tasks (custody, coordination), linked to the estate game. |
| `netsim.py` | Forty groups on a ring with migration; whether a closed "hearth" spreads, with and without a demographic advantage. |
| `stochsim.py` | Finite groups with logit (idiosyncratic) choice at both levels; long-run share of time in each regime. |
| `hiding.py` | Extension: durable wealth can be hidden from peers; a third party (trustee, courts) adds a sanction. |
| `calibrate.py` | Forager-side calibration to Borgerhoff Mulder et al. (2009, Table 2), including shocks pooled through the shared estate and returns that rise with wealth. |

All parameters are illustrative. The directions of the results are the findings; the magnitudes are not. © 2026 Nest Egg Lab. Code and text under CC BY 4.0. Written with the assistance of Claude, an AI model made by Anthropic.

## Empirics

`empirics/build.py` builds the analysis files from the D-PLACE datasets (Ethnographic Atlas, Standard Cross-Cultural Sample) and Glottolog language families; `empirics/tests.py` runs the three tests and writes `empirics/results.csv`; `empirics/pgls.py` reruns them as phylogenetic GLS (Glottolog lineages, Pagel's lambda) with a neighbour-environment proxy for shared shocks, and writes `empirics/results_pgls.csv` (it also needs Glottolog's `values.csv`). The source data are not copied here. Clone them from github.com/D-PLACE (dplace-dataset-ea, dplace-dataset-sccs, dplace-cldf) and fetch Glottolog's `languages.csv` from github.com/glottolog/glottolog-cldf, then set the path at the top of `build.py`. **D-PLACE data are licensed CC BY-NC 4.0** (Kirby et al. 2016, *PLoS ONE*), and the results files are derived from them and carry the same non-commercial licence.
