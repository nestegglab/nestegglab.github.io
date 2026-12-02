# The Estate Game: simulation code

Code behind the model section of Nest Egg Lab Working Paper 4, "The Estate Game: Band–Dynasty Equilibrium from Forager Bands to Family Offices" (research in progress). Python 3 with NumPy; `prop4.py` also uses SymPy and SciPy.

| File | What it does |
|---|---|
| `sim.py` | The two-level model: Bowles and Choi's Civic–Bourgeois game inside groups, and the same game between groups over open or closed estates. Basin shares by estate durability θ and shock correlation ρ. |
| `proofs_check.py` | Numerical checks of Propositions 1–3: corner stability conditions, and nested basins as θ and ρ rise. |
| `prop4.py` | Proposition 4 in closed form (SymPy): the sanction thresholds when wealth can be hidden, checked against `hiding.py`. |
| `radius.py` | Ellison's radius–coradius test for the band–dynasty regime, with uniform mistakes. |
| `netsim.py` | Forty groups on a ring with migration; whether a closed "hearth" spreads, with and without a demographic advantage. |
| `stochsim.py` | Finite groups with logit (idiosyncratic) choice at both levels; long-run share of time in each regime. |
| `hiding.py` | Extension: durable wealth can be hidden from peers; a third party (trustee, courts) adds a sanction. |
| `calibrate.py` | Forager-side calibration to Borgerhoff Mulder et al. (2009, Table 2), including shocks pooled through the shared estate. |

All parameters are illustrative. The directions of the results are the findings; the magnitudes are not. © 2026 Nest Egg Lab. Code and text under CC BY 4.0. Written with the assistance of Claude, an AI model made by Anthropic.
