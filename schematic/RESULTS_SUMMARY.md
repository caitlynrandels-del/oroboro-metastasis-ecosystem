# RESULTS_SUMMARY.md: Oroboro metastasis testbed, ECOSYSTEM ("fish tank") mode

Run on Nov 28 2026, 11:20 AM–11:55 AM MT. Speculative architecture-testbed modeling only. **No clinical claims.** No numbers or citations were invented: every value below comes from `data/analysis/*.csv|json` produced by this run, and the v4 values are recomputed from the v4 raw files.

## 1. Step-1 verdict: v3/v4 were linear and sequential
v3/v4 stepped every cell through fixed stages in a fixed order each month (shed → sponge → circulate/clear → arrest/gate/seed → dormant clear → wake/gate → exit → sponge soak → colonize/fail). Cells were independent inside a month. They were coupled only through summaries from the previous month (load, sponge fill, niche). There was no 3D space, parameters stayed fixed for each run, and experiments changed one or two factors at a time. Code references are in **EXECUTION_MODEL_VERDICT.md**. The re-run below uses only the simultaneous ecosystem method.

## 2. What was run
- **Engine:** `code/eco.py`. It has a 3D body (7 organ ellipsoids, a 16³ voxel signal field), a well-mixed circulation medium, and a porous sponge (circulation reservoir plus one rim per organ). All cells, fields, layers and the sponge update **from one shared snapshot per month**, and every change is applied together. Cross-interactions: Levy-weighted signal (local diffusion and the medium), crowding, shared niche slots, a per-organ immune field with exhaustion, shared sponge saturation, and homing. Details are in MAPPING.md. All coupling strengths are assumptions.
- **Starting point:** v4 `params_calibrated.json` and the v4 public-data targets. The same seeds as v4 were used, so primary shedding is identical and comparisons are **paired by seed**.
- **Arms:**

| Arm | What is on |
|---|---|
| A | Simultaneous update only (no coupling, no layers) |
| Alag | A with v4-style lagged load (diagnostic) |
| B | 3D tank, all coupling, all layers, fixed parameters |
| C0 | B with all parameters sampled jointly per run |
| **C** | C0 with mid-run Poisson shocks. **This is the full ecosystem** |
| Cnw | C without seed-wave shocks |
| Cas | C with random-order asynchronous updates |
| D / Dnw | **Mixed tank**: all five tumour types in one body, with and without seed waves |
| S_* | Follow-ups with one shock type at a time |

  Each arm was run with the sponge OFF and ON.
- **Size:** 27 arm-conditions; **187,200 tanks** (216,000 lineage outcomes); 120 months each. Compute time was **23.3 min** on 8 cores, versus a 1–2 h budget; the engine was faster than expected.
- **Adaptive stop rule (as in v4):** pooled Wilson 95% half-width ≤ 0.01 on P(overt), P(reservoir) and P(eliminated). **25/25 adaptive conditions stopped on precision** (1,400–2,000 seeds per type) and none hit the cap. The async arms used a fixed 400 seeds per type (half-widths 0.010–0.022).

## 3. Integrity
- **Preflight: PASS, 22/22 checks** (`data/preflight_status.txt`). Covered: determinism; whole vs decomposed; reconciliation; async; same shedding as v4 (200/200); shock rate (4.91/run against an expected 5); sponge OFF holds 0 cells; MIDI round trip; v4 directory unchanged.
- **Delta reconciliation every month in every tank:** **22.46 M monthly checks, 0 failures.** Checks were census = sum of 4 parts, stock-flow, Levy ledger = per-part ledgers = Σ weight × events, sponge conservation, and cell conservation.
- **Whole vs decomposed:** 327 tanks (first 3 seeds per type per sync arm; 3 tanks per mixed arm), **0 signature mismatches**. Each part decided against the shared snapshot and the parts were recombined.
- **Update sequence / redstone torch:**
  - The full 6-step sequence ran on all 13 base parameter sets: verified, 0 corrections (`data/update_sequence_log.jsonl`).
  - The torch also ran on every sampled per-run set and every mid-run parameter jump. It made **0 corrections to sampled sets**. It made **1,760 clamp corrections**, all from mid-run parameter jumps that pushed a probability above 1: col_accept 884, salience threshold 876. Nothing was rejected.
  - The preflight self-test made 2 corrections and rejected 1 NaN, as designed.
- The v4 code and params hash is unchanged before and after (`data/v4_unchanged_check.txt`). Nothing was pushed to GitHub.

## 4. Key results vs linear v4 (95% CIs; Δ = paired difference on the same seeds)
| Arm | P(overt) | P(reservoir) | P(eliminated) | Median first overt month | Loss* |
|---|---|---|---|---|---|
| v4 OFF | 0.172 (0.164–0.181) | 0.220 (0.211–0.229) | 0.736 (0.726–0.745) | 51 (48–53) | 6.10 (4.53–8.13) |
| v4 ON | 0.133 (0.127–0.141) | 0.326 (0.316–0.335) | 0.667 (0.658–0.677) | 62 (59–65) | 10.33 (9.06–12.99) |
| **C OFF (full ecosystem)** | **0.269 (0.260–0.278)** | 0.337 (0.328–0.346) | **0.587 (0.577–0.597)** | 54 (52–55) | 11.40 (9.57–13.77) |
| **C ON** | **0.158 (0.150–0.165)** | **0.622 (0.612–0.631)** | **0.373 (0.364–0.383)** | 65 (63–68) | 15.03 (13.02–17.96) |
| Cnw OFF (no seed waves) | 0.149 (0.141–0.158) | 0.184 (0.175–0.193) | 0.786 (0.776–0.796) | 52 (48–54) | 8.18 (6.69–10.66) |
| Cnw ON | 0.091 (0.085–0.097) | 0.327 (0.317–0.336) | 0.671 (0.662–0.681) | 62 (59–66) | 17.04 (15.16–20.33) |
| D OFF (mixed tank) | 0.217 (0.208–0.225) | 0.277 (0.268–0.286) | 0.666 (0.656–0.676) | 54 (52–56) | 8.51 (6.73–10.78) |
| D ON | 0.126 (0.120–0.133) | 0.416 (0.406–0.425) | 0.578 (0.568–0.588) | 64 (62–67) | 15.25 (12.97–18.24) |

\*Loss is the mean squared z over the v4 public-data target terms, **without the circulating-loss term**, for v4 and the ecosystem alike (that split was not recorded here), with bootstrap CIs. It is not comparable to v4's reported 5.02.

**Step-by-step attribution (paired, sponge OFF unless noted):**
1. **Update scheme alone (v4 → A):** P(overt) −0.005 (−0.009, −0.002); P(reservoir) −0.046 (−0.052, −0.040); P(elim) +0.038 (+0.033, +0.043). With the sponge ON: P(overt) −0.011 (−0.015, −0.008).
   - **Almost all of this comes from one mechanism:** in a simultaneous snapshot, a newly shed cell is counted in the load and mean-epi it is judged against. A lone cell therefore scores zero "novelty" on the salience gate and is recycled more often.
   - Lagging that one input (Alag) restores v4's numbers: Alag P(res) 0.226 vs v4 0.220, P(elim) 0.736 vs 0.736.
   - Multi-stage-per-month vs one-transition-per-month by itself changes almost nothing.
2. **3D coupling plus layers (A → B):** P(overt) −0.011 (−0.015, −0.008); ON −0.025 (−0.029, −0.021).
   - Against v4 with all layers, the 3D tank (B) is equal OFF (Δ −0.001, n.s.) and lower ON (−0.010 (−0.015, −0.006)).
3. **Joint variability of every parameter (B → C0):** P(overt) −0.007 (−0.012, −0.002) OFF and −0.007 ON. P(elim) is within ±0.005. **Throwing every variable in at once barely moves the averages.**
4. **Mid-run shocks (C0 → C):** P(overt) **+0.120 (+0.112, +0.128)**, P(elim) **−0.201 (−0.211, −0.191)**; ON +0.066 and −0.295.
   - **The single-shock follow-ups show this is entirely the "new seed wave" shocks.** Seed waves alone gave +0.124 (OFF) and +0.061 (ON).
   - All four other shock types together (Cnw vs C0) gave +0.001 (−0.002, +0.004) OFF and 0.000 (−0.002, +0.002) ON.
   - Seed waves give cells to the ~58% of tanks whose primary shed nothing in 10 years (v4 frailty). That converts would-be "eliminated" tanks into reservoir or overt tanks. Inflammation bursts, permissiveness shifts, immune dips and parameter jumps of the sizes assumed had **no detectable effect** on the 120-month outcomes.
5. **Full ecosystem without the extra cells (v4 → Cnw):** P(overt) −0.022 (−0.028, −0.017) OFF and −0.043 (−0.048, −0.038) ON.
   - **The fish-tank dynamics by themselves slightly *lower* overt risk.**
   - First-overt timing is unchanged (52 vs 51; 62 vs 62).
6. **Async vs sync (C vs Cas, paired):** P(overt) 0.000 (−0.002, +0.002) OFF and −0.001 (−0.007, +0.005) ON. **The update order doesn't matter.**
7. **Sponge ON − OFF:**
   - v4: −0.039 (−0.043, −0.034).
   - Ecosystem without waves (Cnw): **−0.061 (−0.067, −0.055)**.
   - Full ecosystem (C): **−0.112 (−0.118, −0.105)**.
   - The elimination penalty also grows: −0.071 in v4, −0.118 in Cnw, −0.214 in C.
   - **The sponge's effect is amplified in the ecosystem**, because the extra cells from seed waves are partly soaked up and held.
   - The v4 direction holds: lower overt, a larger reservoir, less elimination, and a later first overt (C: 54 → 65).
8. **Solo vs mixed tank:**
   - Without seed waves (Cnw → Dnw), sharing one body with the other four lineages **raises** each lineage's P(overt) by **+0.034 (+0.027, +0.041)** OFF and +0.016 (+0.011, +0.022) ON, and lowers P(elim) by 0.061 and 0.016.
   - This is a genuine co-occupancy interaction. The model shares signal, immune exhaustion, niche slots and load, but this run did **not** separate which of those is responsible.
   - With seed waves the sign flips (−0.051 OFF), because one wave per tank is split across 5 lineages. That is a dilution artifact of the shock design.
9. **Per type:** Lung > Colorectal > Melanoma > ER+ Breast > Prostate in every arm, the same ranking as v4.
   - Cnw OFF: Prostate 0.046, ER+ 0.138, Lung 0.207, Melanoma 0.153, Colorectal 0.202.
   - v4 OFF: 0.052, 0.162, 0.239, 0.183, 0.224.
10. **Organ shares vs MSK-MET:** the fit is worse than v4 in every 3D arm. Mean TVD is 0.078–0.093 (C, Cnw) against 0.047 for v4 OFF. This matches v4's own all-layers arm (0.096), so the ECM layer, which is on in all tank arms, is the likely driver, as v4 found.

## 5. Emergent clusters
- **Spatial** (`data/analysis/spatial_clusters.csv`, organs with ≥ 5 settled cells, first 400 tanks per type). Nearest-neighbour ratio vs uniform:
  - A (no homing) has median **1.02**, i.e. random.
  - B, C and D have medians **0.82–0.87**, and 37–48% of organ groups are clustered (ratio < 0.8).
  - DBSCAN found 24–114 clusters per arm. Every cluster contains cells from more than one shedding month (multi-clone). In the mixed tank, **44/114 (OFF) and 18/40 (ON) clusters hold more than one lineage**.
  - **Caveat:** this clustering comes mostly from the homing rule I put in (A → B). The full ecosystem's extra clustering over B is small (0.816 vs 0.833 OFF) and was not tested formally.
- **Run-trajectory regimes:** k-means picked k = 2 by silhouette (0.46; 0.45 for k = 3, then falling).
  - Regime 0 is a near-empty or quickly cleared tank (dormant 0.3 and overt 0.17 at month 120).
  - Regime 1 is a persistent active tank (dormant 4.2, overt 2.7, sponge 1.8).
  - The full ecosystem moves tanks toward regime 0 (C ON 84% vs A ON 76%).
  - **There are no distinct new dynamical regimes**: the trajectories form a continuum split mainly by how many cells arrived.

## 6. Locked edges (`data/analysis/locked_edges.csv`; fraction of tanks)
| Indicator | C OFF | C ON | D OFF (mixed) | D ON | A OFF (null) |
|---|---|---|---|---|---|
| Sponge membrane fully closed ≥ 12 months | 0 | 0.04% | 0 | 0.30% | 0 |
| Sponge compartment ≥ 95% saturated ≥ 12 months | 0 | 0.12% | 0 | 1.05% | 0 |
| HardCap reached | 0 | 0.02% | 0 | 0 | 0 |
| Locked sponge store (unchanged months 61–120) | — | 3.0% | — | 5.9% | — |
| Niche closed ≥ 12 months | 2.6% | 1.9% | 14.6% | 11.0% | 0 |
| **Frozen dormant pool** (organ with dormant cells, zero exits/fails and constant count, months 61–120) | **5.8%** | **5.4%** | **14.2%** | **10.7%** | 2.8% |
| Medium edge with zero flux variance late | 0.11% | 0.07% | 0.06% | 0.05% | 0 |

Reading: the edges that **lock** in this model are **dormant pools that freeze in place** and **niches that stay full**. Both are much more common in the mixed tank (×2.5–5.5) and roughly double with seed waves. True sponge lock-up (membrane fully closed, saturation, HardCap) is **rare** (≤ 1%). The medium edges essentially never lock. Overt, cleared and lost are irreversible by construction, so they are not counted as emergent.

## 7. Overlaps
- **Mixed tank:**
  - 27.6% (OFF) and 23.8% (ON) of occupied organs hold two or more lineages at month 120.
  - 53.9% and 69.6% of tanks have two or more lineages still present.
  - 30.1% and 13.7% have two or more lineages overt.
  - Without waves: 25.1% / 22.0% of organs, 42.9% / 55.4% of tanks, 23.7% / 11.1% overt.
- **v4 vs full-ecosystem outcome distributions** (overlap coefficient; 1 = identical):

| Distribution | OFF | ON |
|---|---|---|
| First-overt month | 0.94 (KS p = 0.052) | 0.93 (KS p = 0.065) |
| Overt count | 0.90 | 0.97 |
| Reservoir count | 0.88 | **0.70** |

  The two models mostly produce the same distributions. The one real divergence is the size of the held reservoir with the sponge ON.

## 8. Residual patterns
- **Unexplained vs targets:** the worst terms are the same as in v4. Too few multi-organ patients for Prostate and ER+ Breast (z −9.5 / −9.6 in C ON; v4 ON −9.8 / −6.0). ER+ DTC prevalence is too low without waves (z −3.8 / −4.6 vs v4 −2.4 / −2.1). Prostate 10-year incidence falls too low with the sponge ON (Cnw ON z −5.5). The ecosystem **does not fix v4's main misfit** (multi-organ spread) and makes the overall loss worse.
- **Residual dormant pool by organ** (C, first 400 tanks per type): bone > liver > lung > brain > lymph ≈ peritoneum > skin (C OFF: 815, 574, 517, 230, 130, 110, 90 cells). It is about 2× the null arm's pool, with the same organ order.
- **Autocorrelation** of the detrended monthly colonization series (lags 1–12, band ±0.19): a few lags exceed the band in every arm, including the null arm, with signs that are inconsistent across arms. That is consistent with noise plus moving-average detrending artifacts. **No systematic temporal residual structure.**
- **What explains a tank's outcome** (McFadden R² for P(overt), full ecosystem):

| Model | C OFF | C ON | Cnw OFF |
|---|---|---|---|
| Cancer type alone | 0.07 | 0.06 | — |
| + all ~14 jointly sampled parameters | 0.08 | 0.08 | 0.05 |
| + shock counts | 0.13 | 0.11 | — |
| + realized number of cells | **0.57** | **0.48** | **0.72** |

  Throwing in every variable at once adds almost no explanatory power. **What decides a tank is how many cells it happens to receive**, and after that the dormant-exit rate (largest standardized coefficient, +0.70) and the salience threshold (−0.24).

## 9. Mid-run shock effects (event-triggered, vs pseudo-events; `charts/07_shock_event_triggered.png`)
About 10,000 events of each type per arm. Change in colonizations per tank-month (12 months after vs 12 before, minus the same change around random pseudo-events):

| Shock | C OFF | C ON |
|---|---|---|
| Seed wave | **+0.0154 (+0.0138, +0.0170)** | **+0.0041 (+0.0033, +0.0049)** |
| Seed wave: active cells | +1.56 | +0.92 |
| Inflammation | +0.0007 (−0.0009, +0.0022) | CI includes 0 |
| Permissiveness shift | +0.0010 (−0.0004, +0.0024) | CI includes 0 |
| Immune dip | +0.0010 (−0.0004, +0.0025) | CI includes 0 |
| Parameter jump | +0.0009 (−0.0006, +0.0024) | CI includes 0 |

With the sponge ON, the seed-wave colonization pulse is about 73% smaller. **Honest bottom line:** "random variables popping up" matter here only when they add cells.

## 10. Binary / MIDI encoding (a sonification, not a finding)
`midi/`:
- **Files:** 5 solo tanks (one per type, C ON) and 1 mixed tank (D ON). Each has a per-month bit-string file (3 bits per organ: dormant / overt / sponge-held, plus a circulation-reservoir bit) and a .mid file (pitch = organ, velocity = Levy released in that organ that month, 1 beat = 1 month).
- **Solo tanks:** silent for 100–116 of 120 months, with 4–21 notes and 6–13 distinct state words.
- **Mixed tank:** 30 notes, 27 distinct 22-bit words, 29 state changes, and activity from month 12.
- **What it shows:** the state of these tanks is **sparse and bursty**. Long silences are broken by short clusters of events, and once an organ's bits switch on they mostly stay on, which echoes the frozen dormant pools. Piano roll: `charts/10_midi_piano_roll.png`.

## 11. Bottom line
1. v3/v4 were **linear/sequential**, and this run is the first true simultaneous-ecosystem version.
2. Running everything at once in a 3D tank, with every parameter varied jointly, **does not overturn v4**. The update order (sync vs async) doesn't matter. Most of the "simultaneous" effect traces to one bookkeeping choice (whether newcomers count in their own snapshot). Joint variability barely moves the averages. The fish-tank coupling *slightly lowers* overt risk.
3. The big change comes only when random events **add cells** (seed waves). Then the elimination ceiling drops sharply, especially with the sponge ON, where the reservoir nearly doubles.
4. **New, emergent:**
   - lineages sharing a body raise each other's overt risk (+0.034);
   - dormant pools and niches lock in place far more often in a crowded mixed tank;
   - the sponge's protective-but-holding effect grows about 1.6–3× in the ecosystem.
5. The fit to the public data is **worse** than linear v4. That is mainly organ shares (the ECM layer) and v4's unchanged multi-organ misfit.

All coupling strengths and shock sizes are untuned assumptions. This is a toy model; nothing here is clinical guidance.
