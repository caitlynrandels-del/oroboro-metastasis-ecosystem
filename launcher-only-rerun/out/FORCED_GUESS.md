# FORCED GUESS — to be checked later

> **GUESS, forced by rule (game-design mode).** The engine's body-level tumour share did not settle in any arm, so this commits to one answer anyway. Speculative modeling only; no clinical or biological claims; not a forecast about real people.

## Headline

**Each arriving cancer cell ends up cleared 64.7% / tumour 35.3% of the time in the full ecosystem (`C_OFF`), and cleared 94.0% / tumour 6.0% with everything on (`ALL_OFF`). The bottleneck is the number of cells that arrive.**

## Rule

The per-cell absorption split is the one quantity the engine settles on; bottleneck from pseudo-R².
- Split: long-run fate of a newly arrived cell, from the engine's own month-to-month cell-state transition counts (40-year main run, 5 seed blocks), followed to its fixed point.
- Bottleneck: largest McFadden pseudo-R² gain for who has a tumour at 40 years. `C_OFF`: type 0.08 → + parameters 0.10 → + shocks 0.16 → + cells that arrived 0.63. Bodies with zero arriving cells (1.4%) never got a tumour.

**Confidence: MEDIUM**: the split is a fixed point of the engine's own counts and the bottleneck held in every no-push arm. But the body-level share kept moving, and in the full-strength candidate arms the sampled parameters, not cell numbers, added the most pseudo-R².

## Check against the multi-timing asks (80-year runs, `inquire_v2.json`)

No-push `CC_OFF` at 80 years: cleared 67.8% / tumour 32.2% (40-year main run `CC_OFF`: 66.0% / 34.0%).

| Ask | cleared / tumour per cell | cells-arrived pseudo-R² gain |
|---|---|---|
| very_early_1_60 | 67.5% / 32.5% | 0.57 |
| earlier_61_120 | 68.1% / 31.9% | 0.57 |
| now_121_240 | 69.4% / 30.6% | 0.54 |
| tomorrow_241_360 | 69.9% / 30.1% | 0.66 |
| later_361_480 | 69.8% / 30.2% | 0.56 |
| much_later_601_720 | 70.3% / 29.7% | 0.58 |
| short_121_144 | 67.3% / 32.7% | 0.57 |
| long_121_360 | 70.9% / 29.1% | 0.59 |
| half_strength_121_240 | 67.3% / 32.7% | 0.55 |
| random_mix_121_240 | 67.7% / 32.3% | 0.56 |
| repeat_121_240_then_361_480 | 72.6% / 27.4% | 0.47 |
| ON_now_121_240 | 0.0% / 100.0% | 0.44 |
| ON_tomorrow_241_360 | 0.0% / 100.0% | 0.38 |
| ON_repeat_121_240_then_361_480 | 0.0% / 100.0% | 0.36 |
