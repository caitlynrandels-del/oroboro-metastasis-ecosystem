# The launcher's answer: what the result should be, if there ever were one

Speculative modeling only. No clinical or biological claims. Every number below is read from the launcher job's own output files; the text is a fixed template.

**How it was asked.** The Oroboro engine ran through `oro python` with all 42 arms at once (interleaved, not one after another), 5 independent seed blocks, and each simulated body run for 480 months (40 years) instead of 120, so we can see where it settles. Preflight: the copy reproduced 30/30 original tanks exactly, and 30/30 long runs matched the original first 120 months.

## Short answer

**There is no single settled result.** In none of the 42 arms did the share of bodies with a tumour stop moving: it was still changing in the last 10 simulated years (years 30–40).

When asked directly (pushed with every wall candidate for 10 years, then released), the engine in `CC_OFF` stayed shifted after the push was removed (no single attractor; history-dependent); in `CC_ON` stayed shifted after the push was removed (no single attractor; history-dependent).

## Where each main setup is heading

| Setup | tumour share at 10 yr | at 30 yr (start of last window) | at 40 yr | change over last 10 yr [95% CI] | settled? | spread across 5 seed blocks (SD) |
|---|---|---|---|---|---|---|
| everything on at once (carpet, shocks, variability, layers, every wall candidate, archive ledger) (`ALL_OFF`) | 2.0% | 7.9% | 10.2% | +2.3 points [+1.4, +3.2] | no | 1.6 points |
| everything on + sponge (`ALL_ON`) | 0.9% | 4.5% | 6.1% | +1.6 points [+0.8, +2.4] | no | 1.6 points |
| full ecosystem (`C_OFF`) | 26.3% | 51.6% | 59.6% | +8.0 points [+6.3, +9.7] | no | 1.7 points |
| full ecosystem + cilia carpet and strings (`CC_OFF`) | 22.4% | 46.2% | 54.0% | +7.8 points [+6.1, +9.5] | no | 3.1 points |
| full ecosystem + sponge (`C_ON`) | 15.4% | 39.6% | 47.2% | +7.6 points [+6.0, +9.2] | no | 3.4 points |
| carpet + sponge (`CC_ON`) | 13.2% | 36.1% | 43.8% | +7.7 points [+6.0, +9.4] | no | 2.5 points |
| mixed tank (all five types in one body) (`D_OFF`) | 65.0% | 89.5% | 92.5% | +3.0 points [+0.6, +5.4] | no | 4.0 points |
| carpet + every wall candidate at full strength (`Wmax_OFF`) | 2.0% | 7.8% | 10.0% | +2.2 points [+1.3, +3.1] | no | 1.5 points |
| same + sponge (`Wmax_ON`) | 0.9% | 4.5% | 6.1% | +1.6 points [+0.8, +2.4] | no | 1.6 points |
| simple simultaneous update, no 3D coupling (`A_OFF`) | 16.6% | 28.9% | 31.2% | +2.3 points [+1.4, +3.2] | no | 3.4 points |

- **everything on at once (carpet, shocks, variability, layers, every wall candidate, archive ledger):** after 40 years, 10.2% of bodies have a tumour, 11.3% still hold sleeping or sponge-held cells, and 83.3% are fully clear. Over the last 10 years the tumour share moved +2.3 points (not settled); the clear share moved -3.8 points.
- **full ecosystem:** after 40 years, 59.6% of bodies have a tumour, 62.4% still hold sleeping or sponge-held cells, and 30.7% are fully clear. Over the last 10 years the tumour share moved +8.0 points (not settled); the clear share moved -5.4 points.

**Is it slowing down?** Change in the tumour share in each 10-year stretch (from the engine's own curve):

| Setup | years 0–10 | 10–20 | 20–30 | 30–40 |
|---|---|---|---|---|
| `ALL_OFF` | +2.0 points | +2.5 points | +3.4 points | +2.3 points |
| `ALL_ON` | +0.9 points | +1.5 points | +2.1 points | +1.6 points |
| `C_OFF` | +26.3 points | +15.3 points | +10.0 points | +8.0 points |
| `CC_OFF` | +22.4 points | +13.8 points | +10.0 points | +7.8 points |
| `C_ON` | +15.4 points | +14.3 points | +9.9 points | +7.6 points |
| `CC_ON` | +13.2 points | +14.3 points | +8.6 points | +7.7 points |
| `D_OFF` | +65.0 points | +17.5 points | +7.0 points | +3.0 points |
| `Wmax_OFF` | +2.0 points | +2.3 points | +3.5 points | +2.2 points |
| `Wmax_ON` | +0.9 points | +1.5 points | +2.1 points | +1.6 points |
| `A_OFF` | +16.6 points | +7.8 points | +4.5 points | +2.3 points |

## Inquiry: we pushed it and watched where it went back to

- **Entry point:** `oro python /workspace/launcher-only-rerun/job  (ORO_STAGES=inquire)`
- **Call:** `wall.run_wall_tank(P(months=480), [cancer], k, run_eco.ARMS[arm], design_mode, start=121, stop=241)`
- **Baseline:** design_mode='none' (no candidates; same seed, same parameter draws, same shock schedule)
- **Push:** design_mode='max' (all 24 wall candidates included at full strength) present only in months 121-240, then withdrawn
- **Question:** After the push is removed, does the body go back to where it would have been (one attractor) or stay somewhere new?
- **Size:** 3 seed blocks × 30 seeds × 5 cancer types per setup, each body run twice (baseline and pushed) on the same seed.

| Setup | outcome | before push (yr 10) | end of push (yr 20) | 10 yr after removal (yr 30) | end (yr 40) | bodies still different at end |
|---|---|---|---|---|---|---|
| `CC_OFF` | tumour | 26.4% → 26.4% (+0.0 points [+0.0, +0.0]) | 40.9% → 28.2% (-12.7 points [-15.8, -9.5]) | 49.3% → 40.2% (-9.1 points [-11.8, -6.4]) | 55.8% → 49.3% (-6.4 points [-8.8, -4.1]) | 6.9% |
| `CC_OFF` | fully clear | 58.9% → 58.9% (+0.0 points [+0.0, +0.0]) | 48.4% → 68.0% (+19.6 points [+15.9, +23.2]) | 40.4% → 48.7% (+8.2 points [+5.5, +10.9]) | 35.6% → 41.6% (+6.0 points [+3.8, +8.2]) | 6.0% |
| `CC_ON` | tumour | 16.4% → 16.4% (+0.0 points [+0.0, +0.0]) | 31.1% → 17.3% (-13.8 points [-17.0, -10.6]) | 40.2% → 28.2% (-12.0 points [-15.1, -8.9]) | 46.4% → 37.1% (-9.3 points [-12.2, -6.5]) | 10.2% |
| `CC_ON` | fully clear | 41.8% → 41.8% (+0.0 points [+0.0, +0.0]) | 28.9% → 50.0% (+21.1 points [+17.3, +24.9]) | 20.2% → 30.4% (+10.2 points [+7.4, +13.1]) | 18.7% → 25.1% (+6.4 points [+4.2, +8.7]) | 6.4% |

(Each cell: baseline → pushed (difference [95% CI]).)

- **What it gave back (`CC_OFF`):** stayed shifted after the push was removed (no single attractor; history-dependent). Tumour-share difference at the end: -6.4 points; by seed block: -7.3 points, -5.3 points, -6.7 points. Reconciliation failures: 0.
- **What it gave back (`CC_ON`):** stayed shifted after the push was removed (no single attractor; history-dependent). Tumour-share difference at the end: -9.3 points; by seed block: -10.0 points, -8.0 points, -10.0 points. Reconciliation failures: 0.

## The fixed point of the engine's own cell states

- `ALL_OFF`: using the engine's month-to-month cell-state counts, the states a cell can enter and never leave are: dark, overt. Followed to the end, a newly arrived cell ends up dark (cleared) 94.0%, quiet 0.0%, active 0.0%, overt 6.0%.
- `C_OFF`: using the engine's month-to-month cell-state counts, the states a cell can enter and never leave are: dark, overt. Followed to the end, a newly arrived cell ends up dark (cleared) 64.7%, quiet 0.0%, active 0.0%, overt 35.3%.
- `C_ON`: using the engine's month-to-month cell-state counts, the states a cell can enter and never leave are: overt. Followed to the end, a newly arrived cell ends up dark (cleared) 0.0%, quiet 0.0%, active 0.0%, overt 100.0%.

- Read plainly (`ALL_OFF`): each single cell's fate settles, into either cleared or tumour.
- Read plainly (`C_OFF`): each single cell's fate settles, into either cleared or tumour.
- Read plainly (`C_ON`): in the engine's counts, cleared ('dark') cells can come back here, so the only state a cell never leaves is tumour; followed far enough, the per-cell chain ends there.
- Settling of single cells is not the same as the whole body settling: the body-level tumour share in the table above is what tells you whether there is one final result.

## Bottleneck (single biggest limiting factor)

The biggest factor differed by arm: `C_OFF`: number of cells that actually arrived; `C_ON`: number of cells that actually arrived; `CC_OFF`: number of cells that actually arrived; `CC_ON`: number of cells that actually arrived; `Wmax_OFF`: all sampled parameters; `ALL_OFF`: all sampled parameters; `ALL_ON`: all sampled parameters.

| Arm | type only | + all parameters | + shocks | + cells that arrived | bodies with zero cells | tumour share if zero cells / if any |
|---|---|---|---|---|---|---|
| `C_OFF` | 0.08 | 0.10 | 0.16 | 0.63 | 1.4% | 0.0% / 60.4% |
| `C_ON` | 0.11 | 0.13 | 0.18 | 0.60 | 1.4% | 0.0% / 47.9% |
| `CC_OFF` | 0.06 | 0.08 | 0.14 | 0.63 | 1.4% | 0.0% / 54.8% |
| `CC_ON` | 0.09 | 0.12 | 0.16 | 0.59 | 1.4% | 0.0% / 44.4% |
| `Wmax_OFF` | 0.17 | 0.76 | 0.79 | 0.82 | 1.4% | 0.0% / 10.1% |
| `ALL_OFF` | 0.17 | 0.75 | 0.77 | 0.81 | 1.4% | 0.0% / 10.3% |
| `ALL_ON` | 0.13 | 0.77 | 0.78 | 0.82 | 1.4% | 0.0% / 6.2% |

(Values are McFadden pseudo-R² for whether a body has a tumour at 40 years, same recipe as the original analysis.)

## How sure the launcher is

- Seed stability: across 5 independent seed blocks, the final tumour share varied by a median SD of 3.8 points (largest 10.5) across the 42 arms.
- Bookkeeping: 9,705,600 monthly reconciliation checks, 0 failures.
- Inputs: 10/10 engine input files present; not read by any engine code: extra_arms.json5, predator.json5, predator_arms.json5.
- The launcher (`oro`) itself has no prediction logic; it only runs the job. This answer is what the Oroboro engine's own dynamics settle into (or fail to settle into) when run long. It is not a forecast about real people.
