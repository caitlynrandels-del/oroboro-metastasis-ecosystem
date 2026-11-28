# ITERATION_LOG.md: ecosystem run, Nov 28 2026 (times MT)

- **~11:10 AM:** Read the v4 engine (`oro_cascade.py`, `layers.py`, `mdb.py`, `harness_v4.py`, `run_sweep_v4.py`) and v3. Wrote the verdict: linear/sequential (EXECUTION_MODEL_VERDICT.md). v3 and v4 engines differ by one line.
- **Build:**
  - `code/eco.py` (3D tank, snapshot → decide → apply, async and decomposed modes, fields, shocks, monthly reconciliation, lock metrics).
  - `code/update_sequence_eco.py` (copy of v4's routine, log redirected here).
  - Installed `mido` and `scikit-learn` (user site).
- **Smoke tests:** 50 ms per solo tank and 80 ms per mixed tank. Decomposed = whole and determinism 0/40 mismatches. A-arm shedding equals v4 for the same seeds.
  - The null arm showed fewer dormant cells than v4. Traced to newcomers counting in their own snapshot. Added the `lag_env` diagnostic switch and the `Alag_OFF` arm to quantify it, instead of changing the design.
- **11:20 AM:** Preflight **PASS 22/22** (`data/preflight_status.txt`).
- **11:21–11:30 AM:** Main run, 13 arm-conditions (A, Alag, B, C0, C, Cas, D × OFF/ON), all stopped on precision or fixed. Log: `data/run_main.log`.
- **First analysis:** found a large shock effect (P(overt) +0.12).
  - Added follow-up arms to attribute it: S_* (one shock type at a time, same per-type rate) and Cnw (all shocks except seed waves). Ran 11:33–11:45 AM, `data/run_followup.log`.
  - Result: entirely due to seed waves.
- **Mixed tank:** the solo-vs-mixed comparison was confounded by seed-wave dilution (one wave per tank split across 5 lineages). Added Dnw (mixed, no seed waves), 11:51 AM, `data/run_followup2.log`. The clean contrast is Cnw → Dnw (+0.034 P(overt)).
- **11:53 AM:** Analyses (stage 1: arms, comparisons, loss; stage 2: spatial and trajectory clusters, locked edges, overlaps, residuals, shocks). Charts, MIDI encodings, compact CSV export.
- **v4 hash check:** unchanged. Nothing pushed to GitHub.

**Design choices fixed before results (not tuned):** all ECO_DEFAULT coupling strengths, the shock rate and sizes, and the variability widths (MAPPING.md).

**Honest limits:**
- The loss omits the circulating-loss term (the per-route clearance split was not recorded).
- Spatial clustering is largely the homing rule I built in.
- The organ geometry is schematic.
- The mixed tank's co-occupancy effect was not decomposed by mechanism.
- Async arms use 400 seeds per type (wider CIs).
- The detrended-ACF method can create negative autocorrelations at lags of about 6–12.
