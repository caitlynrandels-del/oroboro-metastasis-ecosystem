# EXECUTION_MODEL_VERDICT.md: how the v3/v4 metastasis runs actually executed

Speculative architecture-testbed modeling only. No clinical claims.

**Question (Caitlyn, Nov 28 2026):** were the v3/v4 runs done linearly, one pipeline stage after another, or as a simultaneous non-linear 3D ecosystem where everything interacts at once ("meat thrown into a fish tank")?

## Verdict: linear and sequential. It was not a simultaneous 3D ecosystem.

This was checked against the code itself, `oroboro-multidb-sim-v4/code/oro_cascade.py`. v3 uses the same engine: `diff` shows the only change in v4 is one added line at 355, which normalizes the layer switches.

| Question | Answer | Evidence (file:line, v4 code) |
|---|---|---|
| Time | Discrete monthly steps, 120 months | `oro_cascade.py:379` `for m in range(1, P["months"] + 1)` |
| Order inside a month | **Fixed sequential stages.** (1) new cells detach, (2) reseeding, (3) sponge: kill held cells, release, then the membrane lets circulating cells in, (4) circulating cells: cleared, then arrested, routed, salience-gated and seeded into dormancy, (5) dormant cells: cleared, depth restored, then wake → gate → exit attempt → sponge soak → colonize or fail | `Part.step` `oro_cascade.py:151-306`. Detach at 154-158, reseed 159-174, sponge 179-206, circulation 207-242, dormancy 243-306 |
| Can one cell go through several stages in one month? | **Yes.** The dormant set is picked *after* the circulation stage has run (`di = np.nonzero(st == DORM)` at line 244). So a cell shed this month can arrest, seed, be tested for dormant clearance and wake, all in the same month. A cell the sponge releases (191-197) is processed again in the stages that follow | lines 241, 244, 196 |
| Do cells interact during a month? | **No.** Each cell's fate is drawn from its own counter-based random numbers (lines 52-60) and the parameters. Within a month cells never see each other | `Part.step` docstring line 152: "ONLY local state + the Nexus peer summary" |
| Coupling between cells or parts | **Only through summaries from the previous month.** Load and mean epigenetic state feed the salience threshold. The sponge fill sets availability. Niche occupancy sets niche protection. Each is computed after every part has stepped and is used the next month | summary 390-397 → `make_env(S…)` at 380; sponge fill 405 → `env["sp"]` 384; niche 407-409 → 387 |
| Is the decomposition exact? | Yes. Parts (cells split by id) step independently and recombine to exactly the whole-system result (delta reconciliation). That is only possible because cells don't interact within a month | `reconcile_whole_vs_parts` 504-509; harness check `harness_v4.py:39-50` |
| Space | **None.** An organ is just an integer index (`self.organ`, line 104). Arrest picks an organ by weighted sampling (221-223). Cells have no positions, distances, neighbourhoods or crowding | lines 104, 221-223 |
| Organ-to-organ coupling | None, apart from the shared ECM routing weights (a fixed per-type table) and the shared sponge compartments | `layers.py:62-71` |
| Heat-trace / cell shading | Observer only. It is logged and never fed back into the dynamics | `layers.py:72-77` ("never fed back") |
| Levy weights | A ledger. They count events and set how much sponge content a held cell carries, but they don't drive transitions | `Levy` 90-93; `sp_w` 205, 285 |
| Parameters within a run | **Fixed for the whole run.** The only per-run random parameter is patient frailty, a Gamma multiplier on shedding (`mdb.py:10-15, 28-30`). Levers are constant, with an optional start month (`lever_at` 73-77) | — |
| How experiments were organised | **One factor at a time, plus designed pairs.** 01 single lever (one lever per condition), 03 timing (lever × start month), 04 pairs (two levers), 05 sensitivity (single levers on alternative calibrations), 07 saturation (sponge capacity × shed load), 08 layer ablation (none / only-X / all / leave-one-out), 09 vt profile. Parameters were never sampled jointly, and nothing was perturbed in the middle of a run | `run_sweep_v4.py:9-16` (grids), `20-91` (experiments); `harness_v4.py:71+` (adaptive runner) |
| Mid-run random events | None, apart from each cell's own monthly draws | — |

**Plain-language version.** v4 is a pipeline. Each month, every cell is pushed through the same conveyor belt: leave the tumour, float in the blood, land in an organ, sleep, wake, then grow or fail. The steps always run in that order and each cell is handled on its own. The only way cells "feel" each other is a one-month-old summary: how crowded the body was last month, and how full the sponge was. There is no 3D space. The settings stay fixed for each run, and the experiments changed one or two knobs at a time.

So the answer to "was it already a fish tank?" is **no**. As you asked, the ecosystem re-run in this folder uses only the simultaneous method. See MAPPING.md for how each requested element was built and RESULTS_SUMMARY.md for what changed.
