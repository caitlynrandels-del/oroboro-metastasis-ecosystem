# MAPPING.md: how each requested element is built in ecosystem mode

Speculative modeling only. Every coupling strength below is an **assumption**. No public data measure these quantities. The values were chosen once, before the run, and were not tuned to the results. Defaults are in `code/eco.py` (`ECO_DEFAULT`, `SHOCK_DEFAULT`, `VAR_DEFAULT`).

| Requested | Implementation | Where |
|---|---|---|
| Starting point | The v4 calibrated parameters (`params_calibrated.json`, equal to `params_multidb_main.json`) and the v4 targets (`data/targets/targets.json`: MSK-MET involvement shares, incidence, DTC, multi-organ). v4 code is imported read-only for its counter-based RNG, frailty, targets and loss | `eco.load_base`, `fitscore.py` (v4) |
| 3D spatial domain | Unit-cube body with a 16³ voxel grid. The 7 organs (bone, lung, liver, lymph, brain, skin, peritoneum) are schematic ellipsoids. The geometry is an assumption, not anatomy | `eco.GEOM`, `VOX` |
| Circulation medium | A well-mixed "blood" compartment. Each organ exports a fraction of its local signal to it every month, and the organs take it back up in proportion to their volume. The organ-to-organ medium flux matrix is logged monthly | `Tank.fields` |
| Sponge as a porous region | A circulation reservoir at the centre plus one rim reservoir per organ, using the v4 biological sponge rules (membrane gates, capacity, deformable body up to HardCap, permeability, materials/physics layers). **New:** saturation is partly shared, so each reservoir's availability is also multiplied by (1 − 0.5·global fill^n) | `Tank.snapshot` (sp), `Tank.fields` |
| All components and seeds together | Each "tank" holds every cell, organ, field, layer and the sponge, all at once. **Solo tanks** hold one tumour type, which allows comparison with v4. **Mixed tanks (arm D)** hold all five types' seed streams in one body, sharing organs, niche slots, immune field, sponge, load and signal | `run_tank` |
| Simultaneous update | Each month one snapshot of the whole tank is taken: all cells, organ occupancy, signal, immune field, sponge fill, load, salience environment and crowding positions. **Every** cell's transition is decided from that same snapshot (competing risks, at most one transition per cell per month), and all changes are applied together | `Tank.snapshot` → `Tank.decide` → `Tank.apply` |
| Random-order asynchronous variant | The cells are shuffled each month. Each cell decides from a freshly recomputed snapshot that includes every earlier mover's change (arms Cas_*) | `run_tank(mode="async")` |
| Crowding / niche competition | The colonization threshold rises by 0.02 per settled neighbour within r = 0.03. Niche slots (v4 niche layer) are shared by every lineage in an organ | `_crowd`, `snapshot` niche_open |
| Cell–cell and organ–organ coupling | Colonize, exit and fail events inject a Levy-weighted signal into their organ's voxels, and overt lesion mass emits signal continuously. The signal diffuses locally, decays, and passes through the medium to every organ. Received signal raises arrival weight (×(1 + 1.0·s)), raises the wake hazard (×(1 + 0.5·s)) and lowers the colonization threshold (−0.03·s). So **Levy weights now drive dynamics**, which they did not in v4 | `fields`, `decide` |
| Immune pressure feedback | Per-organ immune field I_o: local load exhausts it (0.3·occ/(5 + occ)) and it recovers 10% per month toward 1. Dormant clearance scales with I_o. The v4 systemic immune layer is kept for circulation | `fields`, `snapshot` |
| Homing → spatial structure | An arresting cell lands near a randomly chosen settled cell in that organ with probability 0.3 (σ = 0.015), otherwise uniformly inside the organ. **Spatial clustering is therefore partly built in.** Arm A has homing at 0 and serves as the control | `_place` |
| All variables at once, sampled jointly | Arms C0, C and D draw every parameter per run, jointly and independently, around the calibrated value: rates ×lognormal(σ = 0.25); probabilities logit-normal (σ = 0.35); thresholds ±N(0, 0.03); Levy weights ×lognormal(0.2); organ permissiveness per organ; sponge gates, permeability and capacity; every layer intensity; every coupling strength; shed multiplier. Each sampled set passes the redstone torch, and corrections are counted | `build_run_params` |
| Random events that pop up mid-run | Poisson-timed shocks, at a rate of 1 per 24 tank-months (about 5 per run). Types: **inflammation burst** (signal injection 1–4 units into one organ); **permissiveness shift** (one organ ×lognormal(0.3), persistent); **immune dip** (systemic and organ immunity ×0.3–0.7 for 3–12 months); **new seed wave** (Poisson(2) extra cells from one primary); **parameter jump** (one of circ_clear, dorm_clear, exit_p, col_accept, valuation threshold or sponge permeability ×lognormal(0.3), persistent, passed through the torch). Every event is logged | `Tank.shocks`; `data/analysis/shock_log.csv.gz` |
| Delta reconciliation | Checked every month in every run: census = sum of the K = 4 parts; stock-flow (census_t = census_{t−1} + inflow − outflow + new cells); Levy total = per-part Levy ledgers = Σ weight × event counts; sponge conservation (absorbed = released + killed + held); total cells conserved. For sync arms, the first 3 seeds per type are also re-run **decomposed**: each part decides independently against the shared snapshot and the parts are recombined. The per-cell signature must equal the whole-tank run's | `Tank.reconcile`; `run_eco.task` |
| Update sequence / redstone torch | v4's `update_sequence.py` is copied as `update_sequence_eco.py` (log redirected to this folder). The full 6-step sequence runs on each arm's base parameter set. The torch (validate/autocorrect) runs on every sampled per-run set and every mid-run parameter jump | `preflight.py`, `eco.build_run_params`, `Tank.shocks` |
| Adaptive precision stop | Same rule as v4: pooled Wilson 95% half-width ≤ 0.01 on P(overt), P(reservoir) and P(eliminated); batches of 200 seeds per type; minimum 400; cap 3000. Async arms use a fixed 400 seeds per type | `run_eco.py` |
| Same seeds as v4 | The cell ids, cell attributes and primary shedding schedule use v4's counter-based draws and frailty. A_OFF sheds exactly the same cells as v4 baseline on the same seeds (200/200 in preflight). Comparisons are therefore **paired by seed** | `eco.shed_counts`, `add_cells` |

## Outcome definitions (identical to v4)
- **Overt:** at least one overt lesion by month 120.
- **Reservoir:** at least one dormant or sponge-held cell at month 120.
- **Eliminated:** no overt, dormant or sponge-held cell.
- **Organ shares:** lesions per organ over all lesions, compared with MSK-MET involvement.
- **Loss:** mean squared z over the v4 public-data target terms. The circulating-loss term is **omitted** for both v4 and ecosystem arms, because this run did not record the per-route clearance split. All loss comparisons use the same reduced term set.

## Operational definitions for the new analyses
- **Emergent spatial clusters.** Per organ with ≥ 5 settled cells, the mean nearest-neighbour distance is divided by its mean under uniform placement in the same ellipsoid (20 Monte Carlo draws). A ratio below 1 means clustered, and below 0.8 counts as "clustered". DBSCAN (eps 0.02, min 3) is also run, counting clusters that contain more than one lineage or more than one shed month (clone).
- **Run-trajectory regimes.** k-means on log census trajectories (circulating, dormant, overt and sponge counts every 6 months) for tanks that shed at least one cell. k is chosen by silhouette from 2 to 6.
- **Locked edges.**
  - The sponge membrane is fully closed (availability 0) for ≥ 12 consecutive months.
  - A sponge compartment stays ≥ 95% saturated for ≥ 12 months.
  - A HardCap month occurs.
  - A sponge store holds cells unchanged through months 61–120 (locked store).
  - An organ's niche stays closed for ≥ 12 months.
  - A **frozen dormant pool**: an organ holds dormant cells through months 61–120 with zero exit or fail events and a constant count.
  - Medium edges with zero flux variance in months 61–120.

  Absorbing states (OVERT, CLEARED, LOST) are irreversible **by construction** and are not counted as emergent locks.
- **Overlaps.** In the mixed tank: organs co-occupied by two or more lineages, and runs with two or more lineages present or overt. Between models: the overlap coefficient of the v4 and full-ecosystem distributions (first-overt month, overt count, reservoir count) and the KS test.
- **Residual patterns.** Target-term z-scores per arm, the dormant pool by organ, the ACF at lags 1–12 of the detrended monthly colonization series, and McFadden pseudo-R² for P(overt) explained by type, then by the sampled parameters, the shock counts, and finally realized shedding.
- **Shock effects.** Event-triggered windows of −12 to +24 months around each shock. The pre/post change (months −12 to −1 vs +1 to +12) is compared with pseudo-events at random months in the same tanks (difference-in-differences, approximate 95% CI). Shocks are assigned at random, so these are causal *within the model*.
- **Binary / MIDI.** Per-month bit words of (dormant present, overt present, sponge-held present) for each organ, plus a circulation-reservoir bit. In the MIDI file, pitch = organ, velocity = Levy weight released in that organ that month (scaled 1–127), and 1 beat = 1 month at 120 bpm. **This is an encoding of the output, not a finding.**
