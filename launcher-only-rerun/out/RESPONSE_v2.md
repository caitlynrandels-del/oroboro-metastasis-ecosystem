# The launcher's answer, v2: asked now, earlier, tomorrow, later, and again

Speculative modeling only. No clinical or biological claims. Every number is read from `out/inquire_v2.json` (and `out/inquire.json` for the first ask); text is a fixed template. 'Points' = percentage points.

## How it was asked

- Entry point: `oro python /workspace/launcher-only-rerun/job_v2  (ORO_STAGES=inquire_v2)`
- Call: `wall.run_wall_tank(P(months=960), [cancer], k, run_eco.ARMS[arm], design_mode, start=, stop=[, design_override=half][, tank_cls=RepeatTank])`
- Each body was run once with no push (baseline) and once per ask, on the same seed: 3 seed blocks × 14 seeds × 5 cancer types = 210 paired bodies per ask; every body runs 960 months (80 years).
- The push in every ask is the engine's existing wall candidates ('max' = all 24 at full strength; 'joint' = the original random half-mix), present only inside the window, then removed.

| Ask | setup | push window (months) | strength | second push |
|---|---|---|---|---|
| very_early_1_60 | CC_OFF | 1–60 | 1.0 | — |
| earlier_61_120 | CC_OFF | 61–120 | 1.0 | — |
| now_121_240 | CC_OFF | 121–240 | 1.0 | — |
| tomorrow_241_360 | CC_OFF | 241–360 | 1.0 | — |
| later_361_480 | CC_OFF | 361–480 | 1.0 | — |
| much_later_601_720 | CC_OFF | 601–720 | 1.0 | — |
| short_121_144 | CC_OFF | 121–144 | 1.0 | — |
| long_121_360 | CC_OFF | 121–360 | 1.0 | — |
| half_strength_121_240 | CC_OFF | 121–240 | 0.5 | — |
| random_mix_121_240 | CC_OFF | 121–240 | random mix | — |
| repeat_121_240_then_361_480 | CC_OFF | 121–240 | 1.0 | 361–480 |
| ON_now_121_240 | CC_ON | 121–240 | 1.0 | — |
| ON_tomorrow_241_360 | CC_ON | 241–360 | 1.0 | — |
| ON_repeat_121_240_then_361_480 | CC_ON | 121–240 | 1.0 | 361–480 |

## Thinking longer: the no-push baseline out to 80 years

- `CC_OFF` tumour share by decade: 10 yr 26.7%, 20 yr 41.0%, 30 yr 51.4%, 40 yr 58.6%, 50 yr 64.3%, 60 yr 67.6%, 70 yr 69.0%, 80 yr 70.0%. Last decade change +1.0 points [-0.4, +2.3] → still moving. Final share by seed block: 67.1%, 70.0%, 72.9%.
- `CC_ON` tumour share by decade: 10 yr 13.8%, 20 yr 28.6%, 30 yr 37.6%, 40 yr 47.6%, 50 yr 53.8%, 60 yr 58.1%, 70 yr 61.4%, 80 yr 63.3%. Last decade change +1.9 points [+0.1, +3.8] → still moving. Final share by seed block: 62.9%, 61.4%, 65.7%.

## Each ask: tumour share, asked minus baseline (points, 95% CI)

| Ask | at end of push | +10 yr | +20 yr | at 80 yr | gap closed from month | bodies still different at 80 yr |
|---|---|---|---|---|---|---|
| very_early_1_60 | -11.9 [-16.3, -7.5] | -7.1 [-10.9, -3.4] | -5.7 [-9.1, -2.3] | -1.9 [-4.2, +0.4] | not closed | 2.9% |
| earlier_61_120 | -11.0 [-15.2, -6.7] | -8.6 [-12.4, -4.8] | -5.7 [-8.9, -2.6] | -1.9 [-3.8, -0.1] | not closed | 1.9% |
| now_121_240 | -13.3 [-17.9, -8.7] | -11.9 [-16.3, -7.5] | -7.1 [-10.6, -3.7] | -2.4 [-4.4, -0.3] | not closed | 2.4% |
| tomorrow_241_360 | -10.0 [-14.1, -5.9] | -7.1 [-10.9, -3.4] | -4.3 [-7.3, -1.2] | -1.9 [-4.2, +0.4] | not closed | 2.9% |
| later_361_480 | -5.7 [-8.9, -2.6] | -6.7 [-10.0, -3.3] | -5.2 [-8.3, -2.2] | -1.9 [-3.8, -0.1] | not closed | 1.9% |
| much_later_601_720 | -2.9 [-5.1, -0.6] | -2.4 [-4.4, -0.3] | -2.4 [-4.4, -0.3] | -2.4 [-4.4, -0.3] | not closed | 2.4% |
| short_121_144 | -1.4 [-3.5, +0.7] | -2.9 [-5.1, -0.6] | -2.9 [-5.1, -0.6] | -0.5 [-1.4, +0.5] | 738 | 0.5% |
| long_121_360 | -22.9 [-28.6, -17.2] | -15.2 [-20.3, -10.2] | -10.5 [-14.8, -6.1] | -5.7 [-9.1, -2.3] | not closed | 6.7% |
| half_strength_121_240 | -10.0 [-14.1, -5.9] | -8.1 [-11.8, -4.4] | -4.8 [-7.6, -1.9] | -1.9 [-3.8, -0.1] | not closed | 1.9% |
| random_mix_121_240 | -3.8 [-7.0, -0.6] | -3.3 [-6.1, -0.6] | -1.4 [-3.9, +1.0] | -1.0 [-2.8, +0.9] | 498 | 1.9% |
| repeat_121_240_then_361_480 | -17.6 [-22.8, -12.5] | -14.3 [-19.0, -9.5] | -11.4 [-15.7, -7.1] | -6.7 [-10.0, -3.3] | not closed | 6.7% |
| ON_now_121_240 | -14.3 [-19.0, -9.5] | -13.3 [-17.9, -8.7] | -11.0 [-15.4, -6.5] | -2.4 [-4.8, +0.1] | not closed | 3.3% |
| ON_tomorrow_241_360 | -8.1 [-11.8, -4.4] | -11.4 [-15.9, -6.9] | -10.0 [-14.1, -5.9] | -5.7 [-9.1, -2.3] | not closed | 6.7% |
| ON_repeat_121_240_then_361_480 | -22.4 [-28.0, -16.7] | -18.6 [-24.0, -13.1] | -14.8 [-19.6, -10.0] | -10.5 [-14.6, -6.3] | not closed | 10.5% |

Fully-clear share, asked minus baseline:

| Ask | at end of push | +10 yr | at 80 yr |
|---|---|---|---|
| very_early_1_60 | +18.1 [+12.9, +23.3] | +3.3 [+0.6, +6.1] | +1.9 [+0.1, +3.8] |
| earlier_61_120 | +15.7 [+10.8, +20.6] | +8.1 [+4.4, +11.8] | +1.9 [+0.1, +3.8] |
| now_121_240 | +21.9 [+16.1, +27.7] | +10.5 [+6.3, +14.6] | +2.9 [+0.6, +5.1] |
| tomorrow_241_360 | +17.6 [+12.5, +22.8] | +8.1 [+4.4, +11.8] | +2.9 [+0.6, +5.1] |
| later_361_480 | +12.9 [+8.3, +17.4] | +7.1 [+3.7, +10.6] | +1.9 [+0.1, +3.8] |
| much_later_601_720 | +8.1 [+4.4, +11.8] | +4.8 [+1.9, +7.6] | +3.3 [+0.9, +5.8] |
| short_121_144 | +11.0 [+6.7, +15.2] | +5.7 [+2.6, +8.9] | +1.0 [-0.4, +2.3] |
| long_121_360 | +30.5 [+24.2, +36.7] | +15.7 [+10.8, +20.6] | +5.2 [+2.2, +8.3] |
| half_strength_121_240 | +13.3 [+8.5, +18.1] | +8.1 [+4.4, +11.8] | +2.4 [+0.3, +4.4] |
| random_mix_121_240 | +6.7 [+3.0, +10.3] | +3.3 [+0.3, +6.4] | +1.0 [-0.4, +2.3] |
| repeat_121_240_then_361_480 | +22.4 [+16.7, +28.0] | +13.8 [+9.1, +18.5] | +5.2 [+2.2, +8.3] |
| ON_now_121_240 | +27.1 [+21.1, +33.2] | +7.6 [+4.0, +11.2] | +1.4 [-0.2, +3.0] |
| ON_tomorrow_241_360 | +21.0 [+15.3, +26.6] | +9.0 [+4.7, +13.4] | +2.4 [+0.3, +4.4] |
| ON_repeat_121_240_then_361_480 | +26.7 [+20.5, +32.8] | +11.9 [+7.3, +16.5] | +4.8 [+1.9, +7.6] |

## What is common across every ask

- **Direction.** At 80 years the tumour share was lower than baseline in 9 of 14 asks, not distinguishable from baseline in 5 (very_early_1_60, tomorrow_241_360, short_121_144, random_mix_121_240, ON_now_121_240), and higher in 0.
- **Does it go back?** The tumour-share gap closed (within 1 point and the CI covering 0 for the rest of the run) in 2 of 14 asks: short_121_144 (from month 738), random_mix_121_240 (from month 498).
- **Per-cell split (`CC_OFF`).** From the engine's month-to-month cell-state counts, a new cell's long-run chance of ending as a tumour was 32.2% with no push and 27.4%–32.7% across the 11 asks (permanent states with no push: dark, overt).
- **Per-cell split (`CC_ON`).** From the engine's month-to-month cell-state counts, a new cell's long-run chance of ending as a tumour was 100.0% with no push and 100.0%–100.0% across the 3 asks (permanent states with no push: overt).
- **Bottleneck.** Adding the number of cells that actually arrived raised the explained share of who gets a tumour (McFadden pseudo-R²) by 0.36–0.66 across the 14 asks with any tumours (no-push: `CC_OFF` 0.57, `CC_ON` 0.45). Cancer type alone: 0.12–0.19.
- **Bookkeeping.** Reconciliation failures across all asks and baselines: 0.

## What depends on timing

| Ask (CC_OFF, full strength, 5–10 yr push) | biggest gap (month) | at end of push | at 80 yr |
|---|---|---|---|
| very_early_1_60 | -13.8 (m72) | -11.9 [-16.3, -7.5] | -1.9 [-4.2, +0.4] |
| earlier_61_120 | -11.0 (m114) | -11.0 [-15.2, -6.7] | -1.9 [-3.8, -0.1] |
| now_121_240 | -13.3 (m234) | -13.3 [-17.9, -8.7] | -2.4 [-4.4, -0.3] |
| tomorrow_241_360 | -10.0 (m360) | -10.0 [-14.1, -5.9] | -1.9 [-4.2, +0.4] |
| later_361_480 | -7.6 (m522) | -5.7 [-8.9, -2.6] | -1.9 [-3.8, -0.1] |
| much_later_601_720 | -3.3 (m750) | -2.9 [-5.1, -0.6] | -2.4 [-4.4, -0.3] |

- **Length:** short_121_144: -0.5 points at 80 yr (peak -4.3 at m162); now_121_240: -2.4 points at 80 yr (peak -13.3 at m234); long_121_360: -5.7 points at 80 yr (peak -22.9 at m360).
- **Strength:** half_strength_121_240: -1.9 points at 80 yr (peak -11.0 at m252); random_mix_121_240: -1.0 points at 80 yr (peak -4.8 at m234); now_121_240: -2.4 points at 80 yr (peak -13.3 at m234).
- **Push, release, push again:** now_121_240: -2.4 points at 80 yr (peak -13.3 at m234); repeat_121_240_then_361_480: -6.7 points at 80 yr (peak -17.6 at m474).
- **Sponge on:** ON_now_121_240: -2.4 points at 80 yr (peak -17.1 at m294); ON_tomorrow_241_360: -5.7 points at 80 yr (peak -11.4 at m480); ON_repeat_121_240_then_361_480: -10.5 points at 80 yr (peak -22.4 at m480).

- **Same ask, earlier run (different seeds, 40-yr horizon):** 'now' push in CC_OFF left the tumour share -6.4 points [-8.8, -4.1] at 40 years; this run's 'now' ask at 40 yr: -7.1 points.

## Stability across seed blocks

| Ask | tumour gap at 80 yr by block |
|---|---|
| very_early_1_60 | +0.0, -4.3, -1.4 |
| earlier_61_120 | -1.4, -2.9, -1.4 |
| now_121_240 | -1.4, -2.9, -2.9 |
| tomorrow_241_360 | +0.0, -1.4, -4.3 |
| later_361_480 | -1.4, -1.4, -2.9 |
| much_later_601_720 | -1.4, -1.4, -4.3 |
| short_121_144 | +0.0, -1.4, +0.0 |
| long_121_360 | -5.7, -5.7, -5.7 |
| half_strength_121_240 | -1.4, -2.9, -1.4 |
| random_mix_121_240 | +0.0, -2.9, +0.0 |
| repeat_121_240_then_361_480 | -7.1, -5.7, -7.1 |
| ON_now_121_240 | +0.0, +0.0, -7.1 |
| ON_tomorrow_241_360 | -7.1, -2.9, -7.1 |
| ON_repeat_121_240_then_361_480 | -5.7, -7.1, -18.6 |

## Caveats

- 80 years is far beyond the engine's 10-year calibration window; long-horizon values show the engine's own dynamics, not anything measured.
- The push uses the engine's assumed candidate effects (one weak prior per channel), not effect sizes from any study.
- In the push-release-push asks, the shedding ('detach') channel is set once per run by the engine, so it applies in the first push window only; all other channels apply in both windows.
- 3 seed blocks of 14 seeds per type is a modest sample; CIs are shown for every gap.
- `oro` itself only runs the job; the answers are the Oroboro engine's dynamics. Not a forecast about real people.
