# From a sequential cascade to a concurrent three-dimensional ecosystem: a stochastic model of metastatic dissemination with physiologically grounded organs, a ciliated-lining construct and provisional cell shading

Caitlyn Randels

*Speculative computational model; no clinical claims. All results describe the behaviour of a simulation, not of patients.*  
*Data, code and analysis outputs: oroboro-metastasis-ecosystem (schematic run) and oroboro-metastasis-ecosystem-bio (bio-grounded run). Run date 28 November 2026.*  

## Abstract

**Background.** An earlier stochastic cascade model of metastatic dissemination (v3/v4), calibrated to public databases, advanced every cell through a fixed sequence of stages each month, with no space and no within-month interaction between cells. We asked whether a concurrent, spatial formulation changes its conclusions, and whether grounding the organs in measured physiology improves the fit. **Methods.** Two runs were performed. In the schematic run, all cells, organs, a circulation medium, an absorptive reservoir ("sponge") and auxiliary layers were updated from one shared snapshot per month in a three-dimensional tank; parameters were sampled jointly per run, and Poisson-timed shocks perturbed runs mid-course. In the bio-grounded run, seven organs received sourced oxygen tension, blood flow, mass, capillary type, tissue stiffness and resident-immune properties, circulation order (venous return to lung; portal drainage to liver), and mass-scaled volumes; nine free couplings were retuned against the v4 targets with a held-out check. Two exploratory additions were made: a ciliated-lining construct with metachronal waves and inter-hair "strings", and a provisional four-band cell-shading observable. Arms were paired by seed and stopped adaptively at a Wilson 95% half-width of 0.01. **Results.** 187,200 and 242,000 tanks were simulated with zero failures in 22,464,000 and 29,040,000 monthly reconciliation checks. v3/v4 were confirmed to be sequential. The full schematic ecosystem raised P(overt) from 0.172 (v4) to 0.269 (0.260–0.278), entirely through seed-wave shocks (C0→C +0.120 (0.112 to 0.128)); other shocks, joint variability and update order had small or null effects. The bio grounding left overt rates unchanged (paired differences −0.004 to 0.000) but redistributed organ involvement: the fit loss was 12.93 vs 11.40 (schematic) and 6.10 (v4), and held-out first-site error was 0.215 vs 0.143 and 0.140. The ciliated lining lowered P(overt) by 0.029 (0.025 to 0.033), an effect requiring the inter-hair strings, while organ–organ tethers had no detectable effect. In the shading observable, "active" dormant cells became overt 7.5× faster per month than "quiet" ones. **Conclusions.** In this model, concurrency and spatial coupling do not overturn the sequential model; cell supply dominates outcomes; physiological grounding changes where, not how often, lesions form, and did not improve agreement with the calibration or held-out targets. Speculative computational model; no clinical claims.

## 1. Introduction

Metastasis is inefficient: most disseminated cells die or remain dormant, and the organs a tumour colonises reflect both circulation and organ-specific permissiveness [1,2]. Stochastic models can make such multistep attrition explicit, but their structure matters: a model that processes cells one stage after another, independently, can differ from one in which cells, organs and microenvironmental fields evolve together and influence each other within the same time step.

Our previous versions (v3/v4) were calibrated to MSK-MET organ-involvement patterns [3,4], recurrence-incidence anchors [5–8], bone-marrow disseminated-tumour-cell prevalence [9] and experimental attrition [2]. This paper asks three questions. (i) How did v3/v4 actually execute: sequentially or concurrently? (ii) If the same cells are placed in a concurrent three-dimensional "ecosystem", with all parameters varied jointly and random events perturbing runs, do the conclusions change? (iii) Does replacing schematic organs by organs with measured physiological properties, including circulation order [1], improve agreement with public targets?

Two exploratory components were also added on request and are reported as such: a ciliated-lining construct ("carpet") loosely grounded in measured ciliary beat frequencies, and a provisional cell-shading observable that bins each cell into one of four tonal bands. Both are labelled as constructs; neither is presented as a validated biological mechanism. Throughout, this is a speculative computational model; no clinical claims are made.

## 2. Methods

### 2.1 Execution-model audit of v3/v4

The v4 engine (oro_cascade.py; v3 differs by one line) was read line by line. Each month, a partition of cells is stepped through fixed stages in a fixed order: detachment, reseeding, sponge exchange, circulation (clearance, arrest, routing, salience gating, seeding) and dormancy (clearance, wake, exit, sponge soak, colonisation or failure). Cells draw from counter-based random streams and never interact within a month; coupling occurs only through previous-month summaries (load, sponge fill, niche occupancy). There is no spatial representation: an organ is an integer index. Parameters are fixed per run, and the experimental designs varied one or two factors at a time. A cell can pass through several stages within one month.

### 2.2 Concurrent three-dimensional ecosystem (schematic run)

Each simulated "tank" is a unit cube containing seven organ ellipsoids (bone, lung, liver, lymph, brain, skin, peritoneum), a voxel signal field, a well-mixed circulation medium, and a porous sponge (a central circulation reservoir plus one rim per organ) obeying the v4 biological sponge rules. Each month a single snapshot of the entire tank is taken (cells, occupancy, signal, immune field, sponge fill, load, salience environment, crowding positions); every cell’s transition is decided against that snapshot as competing risks with at most one transition per cell per month, and all changes are applied together. A random-order asynchronous variant recomputes the snapshot after each mover.

Cross-interactions are: Levy-weighted signal injected by colonisation, exit and failure events and emitted by lesion mass, diffusing locally and through the medium, which raises arrival weight and wake hazard and lowers the colonisation threshold; crowding (colonisation threshold +0.02 per settled neighbour within r = 0.03); shared niche slots; a per-organ immune field depleted by local load; partly shared sponge saturation; and homing (an arriving cell lands near an existing settled cell with probability 0.3). All coupling strengths are assumptions fixed before the run.

Parameters were sampled jointly per run in variability arms (rates log-normal σ = 0.25; probabilities logit-normal σ = 0.35; thresholds ±N(0, 0.03); organ permissiveness, sponge gates and every layer and coupling strength). Poisson-timed shocks (rate 1/24 per tank-month) were of five types: inflammation burst, permissiveness shift, immune dip, new seed wave (Poisson(2) extra cells), and persistent parameter jump. A validation routine ("torch") checked every sampled parameter set and every parameter jump, clamping out-of-range values and rejecting invalid ones.

Arms (Table 1) decompose the transition from v4 to the full ecosystem step by step. Every arm was run with the sponge off and on. Primary shedding used v4’s counter-based draws, so arm A sheds exactly the cells v4 sheds on the same seeds and all comparisons are paired by seed. Each tank ran for 120 months.

**Table 1. Simulation arms. All arms were run with the sponge OFF and ON unless noted; CC and DCC arms exist only in the bio-grounded run.**

| Arm | Content |
|---|---|
| A | simultaneous update only (no coupling, no layers) |
| Alag | A with v4-style one-month-lagged load (diagnostic, OFF only) |
| B | 3D tank, all couplings and layers, fixed parameters |
| C0 | B with joint per-run parameter sampling |
| C | C0 with mid-run shocks: the full ecosystem |
| Cnw | C without seed-wave shocks |
| Cas | C with random-order asynchronous updates |
| D / Dnw | mixed tank: all five tumour types in one body, with / without seed waves |
| S_* | one shock type at a time |
| CC / CCnw | C / Cnw plus the ciliated-lining construct |
| CCcut | CC with inter-hair strings, tethers and adhesion set to zero (OFF only) |
| CCnoT | CC without organ–organ tethers (OFF only) |
| DCC | mixed tank plus the ciliated lining (OFF only) |

### 2.3 Integrity, reconciliation and stopping

Every month in every tank the census was required to equal the sum over K = 4 cell partitions; stock–flow, the Levy ledger, sponge conservation and total-cell conservation were checked. For the first seeds of each synchronous arm the tank was re-run decomposed (each partition deciding against the shared snapshot) and the per-cell signature compared with the whole-tank run. A preflight suite (determinism, decomposition, reconciliation, shock rate, sponge-off emptiness, MIDI round trip, unchanged v4 hash) had to pass before production. Sampling stopped adaptively when the pooled Wilson 95% half-width of P(overt), P(reservoir) and P(eliminated) was ≤ 0.01 (batches of 200 seeds per type, minimum 400, cap 3,000); asynchronous arms used a fixed 400 seeds per type.

### 2.4 Outcomes and fit

Outcomes follow v4: overt (≥ 1 overt lesion by month 120), reservoir (≥ 1 dormant or sponge-held cell at month 120), eliminated (neither). The fit loss is the mean squared z over the v4 public-data target terms (MSK-MET involvement-share total-variation distance (TVD) and multi-organ fraction [3], incidence anchors [5–8], ER+ breast DTC prevalence [9] and the ever-dormant fraction [2]), omitting the circulating-loss term for all models because the per-route clearance split was not recorded. Intervals are Wilson intervals for proportions, paired-difference intervals for deltas and bootstrap intervals for losses.

### 2.5 Bio-grounded organs

Each organ received sourced properties (Table 2): tissue pO2 [10] (cross-checked against [11]), regional blood flow and organ mass from ICRP Publication 89 [12], capillary type [1,13], extracellular-matrix stiffness [14–16], a resident-immune ordinal score informed by [17–19], and peritoneal anatomy [20]. Where no human value was found the property is marked as a proxy (lymph-node and peritoneal pO2 use venous blood, 40 mmHg; peritoneal stiffness uses the median of the other organs) or as unavailable (peritoneal mass and flow).

**Table 2. Organ properties used in the bio-grounded run (params/organ_properties.json). pO2 in mmHg; flow as % of cardiac output (arterial); mass in g; ECM stiffness in kPa; immune score ordinal (assumption). Proxies: lymph and peritoneum pO2 (venous blood), peritoneum stiffness (median); peritoneum mass and flow unavailable.**

| Organ | pO2 | Flow %CO | Mass g | Capillary | ECM kPa | Immune |
|---|---|---|---|---|---|---|
| bone | 48.9 | 3 | 1170 | sinusoidal | 2.5 | 1 |
| lung | 42.8 | 2.5 | 1200 | continuous | 1.96 | 1 |
| liver | 40.6 | — | 1800 | sinusoidal | 5.25 | 2 |
| lymph | 40 | 1.7 | 730 | lymphatic_route | 9.5 | 2 |
| brain | 33.8 | 12 | 1450 | bbb | 1.1 | 0 |
| skin | 24 | 5 | 3300 | continuous | 95 | 1 |
| peritoneum | 40 | — | — | transcoelomic_route | — | 1 |

The mapping from properties to mechanisms is explicit. Arrival routes follow circulation order [1]: venous return reaches the lung first (first-pass capture f_lung), and colorectal portal drainage reaches the liver first (f_liver); prostate has an additional lymphatic route (r_lymph) and colorectal a transcoelomic peritoneal route (r_perit). Downstream arrival is distributed by arterial flow multiplied by a capillary-type factor (sinusoidal e_sin; blood–brain barrier e_bbb) and organ permissiveness raised to a_perm. The wake hazard is scaled by (pO2/40)^b_o2, dormant clearance by an immune gain g_imm, the ECM layer’s arrest and colonisation adjustments by each organ’s log-stiffness relative to the lineage’s organ set, niche slots by organ mass, and medium uptake by flow. Organ volumes were made proportional to ICRP mass on a 24³ grid (signal diffusion rescaled by (24/16)²); preflight required every voxelised volume to be within 25% of target and no overlap.

### 2.6 Retuning and held-out checks

The nine couplings were tuned on arm C_OFF with common random numbers: a 24-point Latin-hypercube screen followed by a compass search (step 0.6 to 0.075 on transformed scales; accept if the loss fell by > 0.15; at most 120 evaluations; 145 evaluations in total) on training seeds 100000–100299; the five best points were rescored on a second block (300000–300299) and the best two-block mean selected. Held-out checks used (a) fresh seeds 200000–200999 and (b) MSK-MET first-site shares [3], which no fit used. A first attempt using Nelder–Mead stalled because its default initial simplex is degenerate for zero-valued coordinates and was abandoned.

### 2.7 Ciliated-lining construct ("carpet" and "strings")

Each organ is lined by 24 phase oscillators ("hairs"). Motile linings use measured beat frequencies: lung airway 14.2 ± 1.3 Hz (tracheal value [21]; basal range 10–20 Hz with metachronal waves [22]; cephalad transport [23]), and brain ependyma 36.4 Hz [24] with spread 9.0 Hz [25], both rodent values used as proxies, coverage 0.2. Other organs carry non-motile primary cilia that sense flow [26,27] and have natural frequency zero. "Strings" are connections: nearest-neighbour hair coupling K_hh with phase lag α = π/4 (producing a metachronal wave; grounded loosely in actin bridges between basal bodies [22]), organ–organ tethers K_oo coupling each organ’s mean phase to its two nearest organs (11 edges), and hair–cell adhesion. Each model month integrates 25 steps of 2 ms of carpet time. Effects: motile carpets sweep arriving cells with probability c_sweep·coverage·R_wave·f̂/F0 (booked as a clearance event); adhesion multiplies landing weight by 1 + c_hold·(1 − R_wave) for motile and 1 + c_hold·r for sensory linings; sensing scales the wake hazard by 1 + c_sense·r·flow; inflammation shocks slow and perturb the target lining. A wave lock is R_wave ≥ 0.9 for ≥ 12 consecutive months; a locked edge is a tether whose 12-month rolling phase-locking value of the organ mean-phase difference reaches ≥ 0.9. Coupling strengths (K_hh 40, K_oo 4, noise 6, c_sweep 0.15, c_hold 0.30, c_sense 0.20) are assumptions and were not tuned. This component is a modelling construct, loosely grounded.

### 2.8 Provisional cell shading

Each cell receives a continuous shade s ∈ [0, 1] each month: 0 if cleared or lost; 0.15 if held in the sponge; 0.30 if circulating; 0.25 + 0.3(1 − depth) + 0.2·[exit or failed attempt this month] if dormant; 0.75 + 0.25·min(1, mass/mass_K) if overt. Cuts at 0.2, 0.4 and 0.7 define four bands: dark (absent), quiet (deep dormancy or transit), active (shallow or attempting dormancy, a micrometastatic proxy) and overt. Each organ voxel takes the brightest band of its settled cells. Levy-weighted events are booked to the band held at the start of the month. Band counts, shade sums and Levy-by-band totals are reconciled whole versus four partitions every month. Shading is observational: outcomes were verified to be bit-identical with and without it. The definition is provisional, adapted from a four-band scheme used in a separate testbed.

### 2.9 Analyses

Spatial clustering: nearest-neighbour ratio against uniform placement within the same ellipsoid (clustered if < 0.8) and DBSCAN. Trajectory regimes: k-means on log census trajectories, k by silhouette. Locked edges: sponge membrane closed ≥ 12 months, sponge ≥ 95% saturated ≥ 12 months, HardCap, locked sponge store, niche closed ≥ 12 months, frozen dormant pool (constant count, no exits or failures, months 61–120), zero-variance medium edges; absorbing states are excluded. Overlaps: lineage co-occupancy in mixed tanks; overlap coefficients and KS tests between v4 and ecosystem distributions. Residuals: target z-scores, residual dormant pool by organ, autocorrelation of detrended colonisation series, and McFadden pseudo-R² for P(overt). Shock effects: event-triggered difference-in-differences against pseudo-events in the same tanks. Binary/MIDI: a per-month bit-word per organ and a MIDI rendering, an encoding of output rather than a finding (Appendix C).

### 2.10 Execution through the launcher

The bio-grounded pipeline was executed through an unmodified copy of the project launcher (oro), whose Python path runs a job script that executes stages as child processes and records each invocation with its parent-process chain. On the Linux host the launcher’s toolchain check reported Python available and the Xcode/visionOS steps unavailable, so no compiled application was built; the three-dimensional environment consists of the simulated voxel tank and a browser viewer served by the launcher. Preflight (status: PREFLIGHT PASS: 34/34 checks) and all production stages ran through the launcher; a stage-order error in the job script (charts before the MIDI encoder) was corrected and the remaining stages resumed through the launcher without re-running any simulation arm. Protected earlier directories were hash-checked before and after (unchanged: True).

## 3. Results

### 3.1 v3/v4 executed sequentially

The audit confirmed that v3/v4 are sequential pipelines: within a month every cell passes through the same ordered stages independently, coupling acts only through one-month-lagged summaries, there is no spatial structure, parameters are constant within a run, and designs were one- or two-factor. The decomposition into independent partitions is exact in v4 precisely because cells do not interact within a month.

### 3.2 Integrity of both runs

Schematic run: 27 arm-conditions, 187,200 tanks, preflight “PREFLIGHT PASS: 22/22 checks”, 22,464,000 monthly reconciliation checks with 0 failures. Bio-grounded run: 34 arm-conditions, 242,000 tanks, preflight “PREFLIGHT PASS: 34/34 checks”, 29,040,000 checks with 0 failures, and 29,040,000 monthly shade reconciliations with 0 failures. Adaptive arms stopped on precision at 1200–2000 seeds per type (bio run). The validation routine made no corrections to sampled parameter sets; its clamps arose from mid-run parameter jumps that pushed probabilities above 1 (bio run: 3266 clamps, none in arms without parameter-jump shocks).

### 3.3 Schematic ecosystem versus v4

**Table 3. Schematic ecosystem: outcomes at 120 months (95% CI). Loss = mean squared z over the v4 target terms without the circulating-loss term.**

| Arm | P(overt) | P(reservoir) | P(eliminated) | Median first overt (month) | Loss |
|---|---|---|---|---|---|
| v4_OFF | 0.172 (0.164–0.181) | 0.220 (0.211–0.229) | 0.736 (0.726–0.745) | 51 | 6.10 (4.53–8.13) |
| v4_ON | 0.133 (0.127–0.141) | 0.326 (0.316–0.335) | 0.667 (0.658–0.677) | 62 | 10.33 (9.06–12.99) |
| A_OFF | 0.166 (0.158–0.175) | 0.172 (0.163–0.181) | 0.775 (0.765–0.784) | 52 | 7.78 (6.44–10.07) |
| C_OFF | 0.269 (0.260–0.278) | 0.337 (0.328–0.346) | 0.587 (0.577–0.597) | 54 | 11.40 (9.57–13.77) |
| C_ON | 0.158 (0.150–0.165) | 0.622 (0.612–0.631) | 0.373 (0.364–0.383) | 65 | 15.03 (13.02–17.96) |
| Cnw_OFF | 0.149 (0.141–0.158) | 0.184 (0.175–0.193) | 0.786 (0.776–0.796) | 52 | 8.18 (6.69–10.66) |
| Cnw_ON | 0.091 (0.085–0.097) | 0.327 (0.317–0.336) | 0.671 (0.662–0.681) | 62 | 17.04 (15.16–20.33) |
| D_OFF | 0.217 (0.208–0.225) | 0.277 (0.268–0.286) | 0.666 (0.656–0.676) | 54 | 8.51 (6.73–10.78) |
| D_ON | 0.126 (0.120–0.133) | 0.415 (0.406–0.425) | 0.578 (0.568–0.588) | 64 | 15.25 (12.97–18.24) |

**Table 4. Schematic run: paired step-by-step attribution (sponge OFF unless the label says otherwise).**

| Step | Arms | ΔP(overt) | ΔP(eliminated) |
|---|---|---|---|
| update scheme (sequential stages -> simultaneous snapshot) | v4_OFF→A_OFF | −0.005 (−0.008 to −0.002) | +0.038 (0.033 to 0.043) |
| self-inclusion of newcomers in the concurrent snapshot | Alag_OFF→A_OFF | +0.002 (−0.000 to 0.005) | +0.038 (0.033 to 0.043) |
| 3D coupling + layers (sync) | A_OFF→B_OFF | −0.011 (−0.015 to −0.008) | +0.006 (0.004 to 0.009) |
| joint parameter variability | B_OFF→C0_OFF | −0.007 (−0.011 to −0.002) | +0.005 (0.001 to 0.010) |
| mid-run shocks | C0_OFF→C_OFF | +0.120 (0.112 to 0.128) | −0.201 (−0.210 to −0.191) |
| only seed_wave shocks vs none (OFF) | C0_OFF→S_seed_wave_OFF | +0.124 (0.117 to 0.132) | −0.199 (−0.209 to −0.190) |
| all shocks except seed waves vs none (OFF) | C0_OFF→Cnw_OFF | +0.001 (−0.002 to 0.004) | 0.000 (−0.003 to 0.002) |
| async vs sync (full ecosystem) | C_OFF→Cas_OFF | 0.000 (−0.002 to 0.002) | +0.002 (−0.001 to 0.004) |
| v4 linear -> full ecosystem WITHOUT seed waves | v4_OFF→Cnw_OFF | −0.022 (−0.028 to −0.017) | +0.050 (0.043 to 0.056) |
| sponge ON-OFF in v4 | v4_OFF→v4_ON | −0.039 (−0.043 to −0.034) | −0.070 (−0.076 to −0.065) |
| sponge ON-OFF inside the full ecosystem | C_OFF→C_ON | −0.112 (−0.118 to −0.105) | −0.214 (−0.222 to −0.205) |
| solo -> mixed tank, both without seed waves | Cnw_OFF→Dnw_OFF | +0.034 (0.027 to 0.041) | −0.061 (−0.068 to −0.054) |

Replacing sequential stages by a simultaneous snapshot changed P(overt) by −0.005 (−0.008 to −0.002) and P(eliminated) by +0.038 (0.033 to 0.043); lagging the self-inclusion of newly shed cells in the load (Alag) restored v4’s values (P(reservoir) 0.226 vs 0.220). Joint variability of all parameters moved P(overt) by −0.007 (−0.011 to −0.002). Mid-run shocks raised P(overt) by +0.120 (0.112 to 0.128); seed waves alone accounted for this (+0.124 (0.117 to 0.132)), whereas the four other shock types together gave +0.001 (−0.002 to 0.004). Update order was immaterial (asynchronous vs synchronous 0.000 (−0.002 to 0.002)). Without seed waves, the ecosystem lowered P(overt) relative to v4 (−0.022 (−0.028 to −0.017)). The sponge effect grew from −0.039 (−0.043 to −0.034) in v4 to −0.061 (−0.067 to −0.055) in the ecosystem without waves and −0.112 (−0.118 to −0.105) with them. Sharing one body with four other lineages (without waves) raised each lineage’s P(overt) by +0.034 (0.027 to 0.041). Figures 1–3 show the tank, the stepwise attribution and the arm-level outcomes.

![Figure 1](figures/sch_03_tank_3d.svg)

*Figure 1. Schematic run. Settled cells at month 120 pooled over the first 400 tanks per type: solo tanks (C_ON; dormant vs overt) and the mixed five-lineage tank (D_ON; coloured by lineage).*

![Figure 2](figures/sch_09_stepwise_decomposition.svg)

*Figure 2. Schematic run. Paired step-by-step differences in P(overt) and P(eliminated), sponge OFF, with 95% CIs.*

![Figure 3](figures/sch_01_arms_vs_v4.svg)

*Figure 3. Schematic run. Outcome probabilities by arm compared with v4.*

### 3.4 Emergent structure in the schematic run

Spatial clustering was largely imposed by the homing rule: arm A (no homing) had a median nearest-neighbour ratio of 1.02, versus 0.83–0.82 in coupled arms, with 47% of organ groups clustered in C_OFF and 44 of 114 DBSCAN clusters in D_OFF containing more than one lineage (Figure 4). Trajectory clustering selected k = 2 (silhouette 0.46): a near-empty regime and a persistent regime, forming a continuum rather than distinct dynamical regimes.

**Table 5. Schematic run: locked edges (fraction of tanks).**

| Arm | Membrane closed ≥12 mo | Sponge ≥95% ≥12 mo | Niche closed ≥12 mo | Frozen dormant pool | Locked sponge store |
|---|---|---|---|---|---|
| A_OFF | 0.00% | 0.00% | 0.0% | 2.8% | 0.0% |
| C_OFF | 0.00% | 0.00% | 2.6% | 5.8% | 0.0% |
| C_ON | 0.04% | 0.12% | 1.9% | 5.4% | 3.0% |
| D_OFF | 0.00% | 0.00% | 14.6% | 14.2% | 0.0% |
| D_ON | 0.30% | 1.05% | 11.0% | 10.7% | 5.9% |

The edges that locked were frozen dormant pools and persistently closed niches, both several-fold more common in the mixed tank; sponge lock-up was rare (Figure 5). In mixed tanks 27.6% of occupied organs held ≥ 2 lineages and 30.1% of tanks had ≥ 2 lineages overt (OFF). v4 and full-ecosystem distributions overlapped strongly (first-overt month 0.94, KS p = 0.052; overt count 0.90); the largest divergence was the reservoir count with the sponge ON (0.70).

![Figure 4](figures/sch_04_spatial_clustering.svg)

*Figure 4. Schematic run. Spatial clustering (nearest-neighbour ratio against uniform placement) by arm.*

![Figure 5](figures/sch_06_locked_edges.svg)

*Figure 5. Schematic run. Locked-edge indicators by arm.*

Residuals: the worst-fitting terms were those of v4, the multi-organ fractions for prostate and ER+ breast (|z| = 9.45 and 9.58 in C_ON). Autocorrelations of detrended colonisation series showed no consistent structure across arms relative to the ±0.189 band. McFadden pseudo-R² for P(overt) in C_OFF was 0.07 for tumour type alone, 0.08 adding all jointly sampled parameters, 0.13 adding shock counts and 0.57 adding the realised number of cells: outcome is governed chiefly by cell supply.

**Table 6. Schematic run: event-triggered change in colonisations per tank-month (12 months after minus 12 before, relative to pseudo-events; 95% CI).**

| Shock | Events (C_OFF) | C_OFF | C_ON |
|---|---|---|---|
| seed_wave | 9,935 | +0.0154 (+0.0138, +0.0170) | +0.0041 (+0.0033, +0.0049) |
| inflammation | 10,121 | +0.0007 (−0.0008, +0.0022) | +0.0004 (−0.0004, +0.0011) |
| perm_shift | 10,111 | +0.0010 (−0.0004, +0.0024) | +0.0001 (−0.0005, +0.0008) |
| immune_dip | 9,855 | +0.0010 (−0.0004, +0.0025) | +0.0003 (−0.0004, +0.0010) |
| param_jump | 10,079 | +0.0009 (−0.0006, +0.0024) | +0.0001 (−0.0006, +0.0008) |

Only seed waves produced a colonisation pulse whose interval excluded zero; it was smaller with the sponge ON (Figure 6).

![Figure 6](figures/sch_07_shock_event_triggered.svg)

*Figure 6. Schematic run. Event-triggered responses around each shock type compared with pseudo-events.*

### 3.5 Bio-grounded organs: retuning

Retuning reduced the held-out loss from 14.63 (initial couplings) to 10.98 (Figure 7). The selected point had training loss 8.91 on block 1 and 11.82 on block 2, indicating appreciable seed noise at n = 300 per evaluation. A diagnostic with the free permissiveness exponent set to zero (physiology-only arrival) gave a held-out loss of 9.59, lower than the tuned value; the search did not find this region. Figure 8 summarises the sourced organ properties entering the mapping.

**Table 7. Tuned couplings (params/bio_couplings_tuned.json).**

| Coupling | Value | Meaning |
|---|---|---|
| f_lung | 0.104 | lung first-pass capture |
| f_liver | 0.193 | liver first-pass capture (portal) |
| e_sin | 0.623 | sinusoid extravasation x |
| e_bbb | 0.272 | BBB extravasation x |
| r_lymph | 0.129 | prostate lymphatic route share |
| r_perit | 0.375 | colorectal transcoelomic share |
| b_o2 | 0.525 | wake ~ (pO2/40)^b |
| g_imm | 0.901 | dormant clearance immune gain |
| a_perm | 1.06 | arrival x permissiveness^a |

![Figure 7](figures/bio_15_tuning_trace.svg)

*Figure 7. Bio-grounded run. Tuning trace on arm C_OFF (training seeds); dashed line, held-out loss of the selected point.*

![Figure 8](figures/bio_11_organ_properties.svg)

*Figure 8. Bio-grounded run. Sourced organ properties (peritoneum and lymph pO2 and peritoneum stiffness are proxies).*

### 3.6 Bio-grounded versus schematic and v4

**Table 8. Schematic versus bio-grounded ecosystem (same seeds). v4 OFF reference: P(overt) 0.172 (0.164–0.181), loss 6.10 (4.53–8.13), involvement TVD 0.047.**

| Arm | P(overt) schematic | P(overt) bio | Loss schematic | Loss bio | Mean involvement TVD |
|---|---|---|---|---|---|
| A_OFF | 0.166 (0.158–0.175) | 0.165 (0.156–0.174) | 7.78 (6.44–10.07) | 9.63 (8.25–11.82) | 0.054 → 0.097 |
| B_OFF | 0.155 (0.147–0.164) | 0.154 (0.146–0.163) | 8.12 (6.65–10.59) | 8.67 (7.13–11.27) | 0.081 → 0.141 |
| C_OFF | 0.269 (0.260–0.278) | 0.268 (0.260–0.277) | 11.40 (9.57–13.77) | 12.93 (11.12–14.93) | 0.078 → 0.159 |
| C_ON | 0.158 (0.150–0.165) | 0.156 (0.149–0.163) | 15.03 (13.02–17.96) | 17.32 (14.72–20.27) | 0.086 → 0.179 |
| Cnw_OFF | 0.149 (0.141–0.158) | 0.147 (0.139–0.155) | 8.18 (6.69–10.66) | 10.17 (8.40–12.93) | 0.090 → 0.173 |
| D_OFF | 0.217 (0.208–0.225) | 0.215 (0.206–0.223) | 8.51 (6.73–10.78) | 8.04 (6.70–10.10) | 0.104 → 0.141 |
| D_ON | 0.126 (0.120–0.133) | 0.122 (0.116–0.129) | 15.25 (12.97–18.24) | 18.22 (16.16–21.56) | 0.093 → 0.177 |

Physiological grounding left overt rates unchanged: paired bio − schematic differences in P(overt) ranged from −0.004 to 0.000 across arms (C_OFF −0.001 (−0.004 to 0.002), n = 10,000 pairs), with a slightly smaller reservoir in C_OFF (−0.008 (−0.012 to −0.005)). It redistributed organ involvement: mean involvement TVD roughly doubled in most arms and the loss rose (C_OFF 12.93 vs 11.40; intervals overlap); the mixed tank was the exception (8.04 vs 8.51). Mechanism effects were reproduced almost exactly; for example mid-run shocks changed P(overt) by +0.119 (bio) vs +0.120 (schematic), and the sponge in the full ecosystem by −0.113 vs −0.112 (Figure 9).

On the held-out first-site shares (Figure 10), mean TVD was 0.140 (0.120–0.176) for v4, 0.143 (0.126–0.165) for the schematic C_OFF and 0.215 (0.193–0.239) for the bio-grounded C_OFF. Bio grounding improved colorectal (TVD 0.254 → 0.150), consistent with portal drainage and the transcoelomic route, but worsened ER+ breast (0.108 → 0.303) and prostate (0.145 → 0.321).

![Figure 9](figures/bio_12_fit_schematic_vs_bio.svg)

*Figure 9. Fit loss to the v4 targets, schematic versus bio-grounded ecosystem (95% bootstrap CIs; lower is closer).*

![Figure 10](figures/bio_16_first_site_heldout.svg)

*Figure 10. Held-out MSK-MET first-site shares (never fitted): mean TVD for v4, the schematic and the bio-grounded ecosystem.*

Pattern analyses in the bio run were qualitatively unchanged: 47% of organ groups clustered in C_OFF (89 DBSCAN clusters); frozen dormant pools in 5.3% (C_OFF) and 12.6% (D_OFF) of tanks; 28.0% of occupied organs co-occupied in D_OFF; worst residuals the prostate and ER+ breast multi-organ fractions (|z| = 8.96, 8.56); pseudo-R² rising from 0.08 to 0.58 when realised cell numbers were added.

### 3.7 Ciliated-lining construct

Measured beat frequencies reproduced the inputs (lung 14.04 Hz, brain 36.28 Hz). Metachronal wave order over months 61–120 was R = 0.66 (lung) and 0.42 (brain), falling to 0.19 when the strings were cut (Figure 11). Wave locks were rare: 1.5% of tanks for the lung and none for the brain. Tanks averaged 4.1 of 11 locked tether edges (0.05 with strings cut; 3.6 without tethers). Most locked edges joined non-motile sensory linings, whose mean phases drift slowly and remain aligned without tethers; edges involving the motile linings almost never locked (lung–brain 0.000).

**Table 9. Ciliated-lining construct: paired effects (95% CI).**

| Comparison | Arms | ΔP(overt) | ΔP(eliminated) |
|---|---|---|---|
| adding the ciliated carpet + strings (OFF) | C_OFF→CC_OFF | −0.029 (−0.033 to −0.025) | +0.035 (0.031 to 0.040) |
| adding carpet + strings (ON) | C_ON→CC_ON | −0.013 (−0.016 to −0.010) | +0.044 (0.040 to 0.048) |
| adding carpet, no seed waves (OFF) | Cnw_OFF→CCnw_OFF | −0.017 (−0.021 to −0.013) | +0.024 (0.020 to 0.028) |
| adding carpet, no seed waves (ON) | Cnw_ON→CCnw_ON | −0.005 (−0.007 to −0.002) | +0.024 (0.021 to 0.027) |
| connecting the strings (cut -> intact) | CCcut_OFF→CC_OFF | −0.020 (−0.024 to −0.016) | +0.023 (0.020 to 0.027) |
| adding organ-organ tethers | CCnoT_OFF→CC_OFF | +0.001 (−0.002 to 0.004) | 0.000 (−0.003 to 0.003) |
| carpet with strings cut vs no carpet | C_OFF→CCcut_OFF | −0.010 (−0.012 to −0.007) | +0.011 (0.009 to 0.014) |
| mixed tank + carpet | D_OFF→DCC_OFF | −0.014 (−0.018 to −0.010) | +0.025 (0.020 to 0.029) |
| sponge ON-OFF with carpet | CC_OFF→CC_ON | −0.095 (−0.102 to −0.089) | −0.210 (−0.219 to −0.201) |

Adding the lining reduced P(overt) by 0.029 (0.025 to 0.033) and raised elimination by +0.035 (0.031 to 0.040). Connecting the inter-hair strings accounted for −0.020 (−0.024 to −0.016) of this, whereas organ–organ tethers had no detectable effect (+0.001 (−0.002 to 0.004)). Seeding shifted away from the lung (lung share for lung-type tanks −0.039, prostate −0.035) toward the brain (+0.020 for lung type). With the sponge ON, tanks in the highest tertile of motile wave order had lower P(overt) than the lowest tertile (0.131 (0.120–0.143) vs 0.158 (0.146–0.171)); with the sponge OFF no monotone trend was seen (Figure 12).

![Figure 11](figures/bio_17_carpet_synchrony.svg)

*Figure 11. Ciliated-lining construct. Left, metachronal wave order by organ and arm (months 61–120); right, fraction of tanks with a wave lock.*

![Figure 12](figures/bio_19_carpet_effects.svg)

*Figure 12. Ciliated-lining construct. Paired differences in P(overt), P(reservoir) and P(eliminated) (95% CI).*

### 3.8 Provisional cell shading

**Table 10. Provisional shading: share of cell-months per band by organ, arm C_OFF (cells that ever settled in the organ; cleared or lost cells are dark).**

| Organ | Dark | Quiet | Active | Overt | Cell-months |
|---|---|---|---|---|---|
| bone | 0.08 | 0.57 | 0.04 | 0.30 | 217,657 |
| lung | 0.08 | 0.41 | 0.04 | 0.48 | 365,909 |
| liver | 0.15 | 0.39 | 0.02 | 0.44 | 443,332 |
| lymph | 0.30 | 0.67 | 0.00 | 0.03 | 45,764 |
| brain | 0.02 | 0.40 | 0.15 | 0.44 | 147,446 |
| skin | 0.13 | 0.51 | 0.03 | 0.33 | 88,430 |
| peritoneum | 0.07 | 0.31 | 0.06 | 0.56 | 111,255 |

**Table 11. Provisional shading: month-to-month band transition probabilities, C_OFF, all organs (rows: band at month start or newly shed).**

| From | Dark | Quiet | Active | Overt |
|---|---|---|---|---|
| dark | 1.000 | 0.000 | 0.000 | 0.000 |
| quiet | 0.012 | 0.978 | 0.005 | 0.006 |
| active | 0.003 | 0.083 | 0.868 | 0.045 |
| overt | 0.000 | 0.000 | 0.000 | 1.000 |
| new | 0.070 | 0.930 | 0.000 | 0.000 |

Shading reconciled exactly. In C_OFF the brain had the largest active share (0.15) and lymph was almost entirely quiet or dark (0.67 quiet). With the sponge ON the dark share rose to 0.25–0.38 across organs. Active cells became overt with monthly probability 0.045 versus 0.006 for quiet cells, and overt was absorbing; with the sponge ON, 0.185 of newly shed cells went directly dark (vs 0.070). Levy-weighted events were booked 85% to quiet and 15% to active cells in C_OFF (11.5% active with the ciliated lining). Mean shade in the last 12 months was 0.65 in tanks that became overt, 0.26 in dormant-only tanks and 0.001 in eliminated tanks. More than 99% of organ voxel-months were dark (Figures 13–15).

![Figure 13](figures/bio_20_shade_bands_by_organ.svg)

*Figure 13. Provisional cell shading: band shares of cell-months by organ for selected arms.*

![Figure 14](figures/bio_21_shade_transitions.svg)

*Figure 14. Provisional cell shading: monthly band-transition matrices for C_OFF (all organs, lung, liver).*

![Figure 15](figures/bio_22_shade_3d_snapshots.svg)

*Figure 15. Provisional cell shading: three-dimensional shaded snapshots of one recorded tank at months 24, 60 and 120 (blue quiet, amber active, red overt).*

## 4. Discussion

Rebuilding a sequential cascade as a concurrent three-dimensional ecosystem did not overturn its conclusions. The update scheme mattered only through one bookkeeping choice (whether newly shed cells count in the load they are judged against), the update order did not matter, and jointly varying every parameter barely moved averages. The single large effect came from shocks that add cells, and the strongest predictor of a tank’s outcome was the realised number of cells it received. Spatial and co-occupancy interactions produced measurable but modest effects: co-occupancy raised overt risk in mixed tanks, dormant pools and niches locked more often there, and the absorptive reservoir’s effect was amplified when additional cells arrived.

Grounding the organs in measured physiology changed where lesions formed but not how often. This is expected structurally: overt probability is governed by supply and dormancy exit, whereas organ properties enter mainly through routing and organ-specific modifiers. The direction of the fit change is informative. Circulation order and portal drainage [1] improved colorectal first-site shares, but flow- and capillary-weighted routing shifted breast and prostate away from their observed distributions, and the free permissiveness exponent added nothing on held-out data. Measured organ properties are therefore not sufficient, in this model, to reproduce organ tropism; the organ-specific permissiveness learned by the calibrated v4 model encodes information that the physiological quantities used here do not.

The ciliated-lining construct behaved as a coordinated clearance mechanism whose effect depended on inter-hair coupling. Its grounding is loose: measured beat frequencies [21,24,25] and the existence of metachronal waves and mucociliary transport [22,23] motivate the structure, but the sweep, adhesion and sensing strengths are assumptions, and the time compression of carpet dynamics into model months is arbitrary. The finding that most “locked” tether edges connect non-beating linings, and lock without tethers, shows that phase-locking statistics on such constructs require null comparisons. The shading observable is purely descriptive; it shows that a cell’s monthly band carries prognostic information within the model (active cells convert roughly an order of magnitude faster than quiet cells), which follows partly from its definition.

## 5. Limitations

- All results are properties of a simulation; no clinical claims are made.
- Ecosystem coupling strengths, shock sizes and the ciliated-lining parameters are untuned assumptions; the geometry is schematic and organ volumes are scaled ellipsoids.
- The loss omits the circulating-loss term for all models; values are not comparable with v4’s published loss.
- Several organ properties are proxies (lymph-node and peritoneal pO2, peritoneal stiffness) or unavailable (peritoneal mass and flow); stiffness values combine modalities and species and are used only as a log-scale order; the immune score is ordinal.
- The tuning objective was noisy at 300 tanks per evaluation; the selected point was not the best held-out point (a_perm = 0 was better).
- Spatial clustering is largely imposed by the homing rule. Brain beat frequencies are rodent values. Small inconsistencies were noted in voxel-month totals for two organs (lung, peritoneum) that do not affect cell-level counts.
- The cell-shading definition is provisional and observational; it does not feed back into the dynamics.
- On the Linux host the launcher could not build a native application; the three-dimensional environment is the simulated voxel tank and a browser viewer.

## 6. Conclusion

In this stochastic model, a concurrent three-dimensional ecosystem reproduces the conclusions of the sequential cascade; outcomes are dominated by cell supply, and random events matter chiefly when they add cells. Physiologically grounded organs redistribute lesions without changing their frequency and, as implemented here, worsen agreement with both calibration and held-out organ-distribution targets. A ciliated-lining construct acts as a coupling-dependent clearance mechanism, and a provisional shading observable separates quiet from active dormancy. Speculative computational model; no clinical claims.

## References

1. Massagué J, Obenauf AC. Metastatic colonization by circulating tumour cells. Nature. 2016;529(7586):298–306. doi:10.1038/nature17038. PMID 26791720. PMC5029466.
2. Luzzi KJ, MacDonald IC, Schmidt EE, Kerkvliet N, Morris VL, Chambers AF, et al. Multistep nature of metastatic inefficiency: dormancy of solitary cells after successful extravasation and limited survival of early micrometastases. Am J Pathol. 1998;153(3):865–873. doi:10.1016/S0002-9440(10)65628-3. PMID 9736035.
3. Nguyen B, Fong C, Luthra A, Smith SA, DiNatale RG, Nandakumar S, et al. Genomic characterization of metastatic patterns from prospective clinical sequencing of 25,000 patients. Cell. 2022;185(3):563–575.e11. doi:10.1016/j.cell.2022.01.003. PMID 35120664. Data: cBioPortal study msk_met_2021; Zenodo record 5801902.
4. Cerami E, Gao J, Dogrusoz U, Gross BE, Sumer SO, Aksoy BA, et al. The cBio cancer genomics portal: an open platform for exploring multidimensional cancer genomics data. Cancer Discov. 2012;2(5):401–404. doi:10.1158/2159-8290.CD-12-0095. PMID 22588877.
5. Stensland KD, Caram MEV, Herr DJ, Burns JA, Baker L, Kim HM, et al. National long-term survival estimates after radical prostatectomy for prostate cancer. Urology. 2024;184:135–141. doi:10.1016/j.urology.2023.10.018. PMID 37951360.
6. Pan H, Gray R, Braybrooke J, Davies C, Taylor C, McGale P, et al. 20-year risks of breast-cancer recurrence after stopping endocrine therapy at 5 years. N Engl J Med. 2017;377(19):1836–1846. doi:10.1056/NEJMoa1701830. PMID 29117498.
7. Potter AL, Costantino CL, Suliman RA, Haridas CS, Senthil P, Kumar A, et al. Recurrence after complete resection for non-small cell lung cancer in the National Lung Screening Trial. Ann Thorac Surg. 2023;116(4):684–692. doi:10.1016/j.athoracsur.2023.06.004. PMID 37356517.
8. Nors J, Iversen LH, Erichsen R, Gotschalck KA, Andersen CL. Incidence of recurrence and time to recurrence in stage I to III colorectal cancer: a nationwide Danish cohort study. JAMA Oncol. 2024;10(1):54–62. doi:10.1001/jamaoncol.2023.5098. PMID 37971197.
9. Braun S, Vogl FD, Naume B, Janni W, Osborne MP, Coombes RC, et al. A pooled analysis of bone marrow micrometastasis in breast cancer. N Engl J Med. 2005;353(8):793–802. doi:10.1056/NEJMoa050434. PMID 16120859.
10. Carreau A, El Hafny-Rahbi B, Matejuk A, Grillon C, Kieda C. Why is the partial oxygen pressure of human tissues a crucial parameter? Small molecules and hypoxia. J Cell Mol Med. 2011;15(6):1239–1253. doi:10.1111/j.1582-4934.2011.01258.x. PMC4373326.
11. McKeown SR. Defining normoxia, physoxia and hypoxia in tumours—implications for treatment response. Br J Radiol. 2014;87:20130676. doi:10.1259/bjr.20130676. PMC4064601.
12. ICRP. Basic anatomical and physiological data for use in radiological protection: reference values. ICRP Publication 89. Ann ICRP. 2002;32(3–4). Tables 2.8, 2.15 and 2.40.
13. Hennigs JK, Matuszcak C, Trepel M, Körbelin J. Vascular endothelial cells: heterogeneity and targeting approaches. Cells. 2021;10(10):2712. doi:10.3390/cells10102712. PMC8534745.
14. Guimarães CF, Gasperini L, Marques AP, Reis RL. The stiffness of living tissues and its implications for tissue engineering. Nat Rev Mater. 2020. doi:10.1038/s41578-019-0169-1. Supplementary Table S1.
15. Jansen LE, Birch NP, Schiffman JD, Crosby AJ, Peyton SR. Mechanics of intact bone marrow. J Mech Behav Biomed Mater. 2015;50:299–307. doi:10.1016/j.jmbbm.2015.06.023. PMC4554886.
16. Shear wave elastography parameters of normal soft tissues of the neck. Biomed Pap Med Fac Univ Palacky Olomouc Czech Repub. 2017. doi:10.5507/bp.2017.024. PMID 28546639.
17. Guan F, Wang R, et al. Tissue macrophages: origin, heterogeneity, biological functions, diseases and therapeutic targets. Signal Transduct Target Ther. 2025;10:93. doi:10.1038/s41392-025-02124-y. PMC11889221.
18. Gao B, Radaeva S. Natural killer and natural killer T cells in liver fibrosis. Biochim Biophys Acta. 2013;1832(7):1061–1069. doi:10.1016/j.bbadis.2012.09.008. PMC3552008.
19. Aegerter H, Lambrecht BN, Jakubzick CV. Biology of lung macrophages in health and disease. Immunity. 2022;55(9):1564–1580. doi:10.1016/j.immuni.2022.08.010. PMC9533769.
20. Solass W, Horvath P, Struller F, et al. Functional vascular anatomy of the peritoneum in health and disease. Pleura Peritoneum. 2016;1(3):145–158. doi:10.1515/pp-2016-0015. PMC6328070.
21. Rutland J, Griffin WM, Cole PJ. Human ciliary beat frequency in epithelium from intrathoracic and extrathoracic airways. Am Rev Respir Dis. 1982;125(1):100–105. doi:10.1164/arrd.1982.125.1.100. PMID 7065498.
22. Bustamante-Marin XM, Ostrowski LE. Cilia and mucociliary clearance. Cold Spring Harb Perspect Biol. 2017;9:a028241. PMC5378048.
23. Tilley AE, Walters MS, Shaykhiev R, Crystal RG. Cilia dysfunction in lung disease. Annu Rev Physiol. 2015;77:379–406. doi:10.1146/annurev-physiol-021014-071931. PMC4465242.
24. O'Callaghan C, Sikand K, Chilvers MA. Analysis of ependymal ciliary beat pattern and beat frequency using high speed imaging: comparison with the photomultiplier and photodiode methods. Cilia. 2012;1:8. PMC3555703.
25. Scopulovic L, Francis D, Pandzic E, Francis R. Quantifying cilia beat frequency using high-speed video microscopy: assessing frame rate requirements when imaging different ciliated tissues. Physiol Rep. 2022;10:e15349. PMC9178357.
26. Spasic M, Jacobs CR. Primary cilia: cell and molecular mechanosensors directing whole tissue function. Semin Cell Dev Biol. 2017;71:42–52. PMC5922257.
27. Nauli SM, Jin X, AbouAlaiwi WA, El-Jouni W, et al. Non-motile primary cilia as fluid shear stress mechanosensors. Methods Enzymol. 2013;525:1–20. PMC4096622.

## Appendix A. Reproducibility

Code, parameters, analysis tables and logs are in the two run directories (schematic: oroboro-metastasis-ecosystem; bio-grounded: oroboro-metastasis-ecosystem-bio). Every number in this paper is read by the manuscript builder from data/analysis/*.csv and *.json, params/*.json and data/tune/*.csv of those runs. The bio-grounded run was executed through the launcher; its manifest (launcher/logs/eco-bio_manifest.json) records each invocation and the parent-process chain.

## Appendix B. Mapping of organ properties to mechanisms

- Circulation order: venous return → lung first-pass capture (f_lung); colorectal portal drainage → liver first-pass capture (f_liver); prostate lymphatic route share (r_lymph); colorectal transcoelomic share (r_perit).
- Downstream arrival ∝ arterial flow × capillary factor (sinusoidal e_sin; blood–brain barrier e_bbb) × permissiveness^a_perm.
- Wake hazard × (pO2/40)^b_o2; dormant clearance × immune gain g_imm (ordinal score); ECM-layer arrest/colonisation adjustments by log-stiffness; niche slots ∝ organ mass; medium uptake ∝ flow; organ volume ∝ ICRP mass.

## Appendix C. Binary and MIDI encoding (supplementary encoding)

Each monitored tank is written as a per-month bit word: for each organ, dormant present, overt present, sponge-held present and, in the bio run, two bits for the brightest provisional shade band; one further bit marks the circulation reservoir. The words are rendered as MIDI (pitch = organ, velocity = Levy weight released, one beat per month; shade tracks at pitch + 24 + 3 × band). In the bio-run mixed tank (D_ON, seed 10) the encoding has 36 bits per month, 20 distinct words, 22 state changes and 90 silent months. Carpet files render beat frequencies four octaves up (lung exemplar 14.45 Hz beat, 4.82 Hz wave) with percussion for wave locks, tether locks and sweeps. This is an encoding of model output, not a finding (Figure 16).

![Figure 16](figures/sch_10_midi_piano_roll.svg)

*Figure 16. Supplementary encoding. Piano-roll rendering of the MIDI encoding of exemplar tanks (schematic run).*

## Appendix D. Data availability

Large raw outputs (per-run pickles and compressed per-tank tables) are held with the run directories and are not reproduced here. Organ-property sources are listed with URLs and quoted values in SOURCES.md of the bio-grounded run; calibration-target provenance is in the v4 SOURCES.md.
