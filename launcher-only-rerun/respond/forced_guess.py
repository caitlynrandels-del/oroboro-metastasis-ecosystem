#!/usr/bin/env python3
"""FORCED GUESS (game mode). Always commits to ONE best guess, even when nothing converges, by a fixed deterministic rule over the
engine's own outputs (out/inquire_v2.json, out/converged.json). Writes out/FORCED_GUESS.md and out/forced_guess.json.
No invented values: every input number is read from those files; the rule's arithmetic is stated in full. No clinical claims."""
import os, json, math, statistics as stt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.environ.get("LO_OUT", os.path.join(ROOT, "out"))
I = json.load(open(os.path.join(OUT, "inquire_v2.json"))); C = json.load(open(os.path.join(OUT, "converged.json")))
mo = I["months"]; H = I["horizon"]; NDEC = H // 120
def decades(curve): return [curve[mo.index(120 * d)] for d in range(1, NDEC + 1)]
def limit(levels, n_last):
    """Rule: per-decade increments d_i; r = geometric mean of d_(i+1)/d_i over the last n_last increments;
    if all those increments > 0 and 0 < r < 1: limit = last level + d_last * r / (1 - r) (sum of the geometric tail), capped at 1.
    Otherwise (no deceleration): limit = last level (no extrapolation)."""
    d = [levels[0]] + [levels[i] - levels[i - 1] for i in range(1, len(levels))]; t = d[-n_last:]
    if min(t) <= 0: return levels[-1], None
    rs = [t[i + 1] / t[i] for i in range(len(t) - 1)]; r = math.exp(sum(math.log(x) for x in rs) / len(rs))
    if not (0 < r < 1): return levels[-1], r
    return min(1.0, levels[-1] + d[-1] * r / (1 - r)), r
arm = "CC_OFF"; curves = {"no push (baseline)": I["baselines"][arm]["overt_any"]["curve"]}
for n, o in I["asks"].items():
    if I["query"]["asks"][n]["arm"] == arm: curves[n] = [b + x for b, x in zip(curves["no push (baseline)"], o["overt_any"]["diff_curve"])]
rows = {}
for n, cv in curves.items():
    lv = decades(cv); l4, r4 = limit(lv, 4); l3, _ = limit(lv, 3); l5, _ = limit(lv, 5)
    rows[n] = dict(levels=lv, limit=l4, ratio=r4, limit_alt3=l3, limit_alt5=l5)
lims = sorted(v["limit"] for v in rows.values()); head = stt.median(lims)
q = stt.quantiles(lims, n=4) if len(lims) >= 4 else [lims[0], head, lims[-1]]; iqr = q[2] - q[0]
alt = [abs(v["limit_alt3"] - v["limit"]) for v in rows.values()] + [abs(v["limit_alt5"] - v["limit"]) for v in rows.values()]; sens = max(alt)
spread = max(iqr, sens); conf = "HIGH" if spread < 0.03 else ("MEDIUM" if spread < 0.08 else "LOW")
B = I["baselines"][arm]; cell = B["cell_limit"]
bn = {n: o["bottleneck"]["type_plus_cells"] - o["bottleneck"]["type_only"] for n, o in I["asks"].items() if o["bottleneck"] and I["query"]["asks"][n]["arm"] == arm}
bb = B["bottleneck"]; bgain = bb["type_plus_cells"] - bb["type_only"] if bb else None
cb = C["bottleneck"].get("CC_OFF", {})
pc = lambda x: f"{100 * x:.1f}%"
L = []; W = L.append
W("# FORCED GUESS — to be checked later"); W("")
W("> **This is a GUESS, forced by rule because the engine did not settle on its own.** Game-design mode. Speculative modeling only; no clinical or biological claims. Not a forecast about real people.")
W("")
W("## Headline (one answer)"); W("")
W(f"**If the full ecosystem with the cilia carpet (`{arm}`, sponge off) were left running forever, the engine's best guess is that about {pc(head)} of bodies would end up with a tumour.** "
  f"The bottleneck is **how many cancer cells actually arrive**; and each single arriving cell ends up cleared {pc(cell['dark'])} / tumour {pc(cell['overt'])} of the time.")
W(""); W(f"**Confidence: {conf}** (rule: HIGH if the spread is under 3 points, MEDIUM under 8, LOW otherwise; spread here = {100*spread:.1f} points, the larger of the IQR across asks ({100*iqr:.1f}) and the window-length sensitivity ({100*sens:.1f})).")
W(""); W("## The exact rule"); W("")
W(f"1. Take the engine's tumour-share curve for `{arm}` at each decade (10, 20, … {H // 12} years), for the no-push baseline and for every `{arm}` ask in `inquire_v2.json` (asked curve = baseline + paired difference): {len(rows)} curves.")
W("2. Per-decade increments d₁…d₈. r = geometric mean of d(i+1)/d(i) over the last 4 increments.")
W("3. If those increments are all positive and 0 < r < 1: limit = last level + d_last × r / (1 − r) (the remaining geometric tail), capped at 100%. Otherwise limit = last level.")
W("4. Headline = the median limit across all curves. Sensitivity: the same rule with the last 3 and last 5 increments.")
W("5. Per-cell split = long-run fate of a newly arrived cell from the engine's own month-to-month cell-state counts (no-push baseline). Bottleneck = factor adding the most McFadden pseudo-R² for who gets a tumour.")
W(""); W("## Inputs and per-curve limits (all from the engine)"); W("")
W("| Curve | tumour share by decade | r | limit (last 4) | last 3 | last 5 |"); W("|---|---|---|---|---|---|")
for n, v in rows.items():
    W(f"| {n} | " + ", ".join(pc(x) for x in v["levels"]) + f" | {v['ratio']:.3f} | {pc(v['limit'])} | {pc(v['limit_alt3'])} | {pc(v['limit_alt5'])} |" if v["ratio"] else
      f"| {n} | " + ", ".join(pc(x) for x in v["levels"]) + f" | — | {pc(v['limit'])} | {pc(v['limit_alt3'])} | {pc(v['limit_alt5'])} |")
W(""); W(f"Median {pc(head)}; quartiles {pc(q[0])}–{pc(q[2])}; range {pc(lims[0])}–{pc(lims[-1])}.")
W(""); W("## Bottleneck evidence"); W("")
if bgain is not None: W(f"- 80-year no-push baseline (`{arm}`): cancer type alone {bb['type_only']:.2f}; type + cells that arrived {bb['type_plus_cells']:.2f} (+{bgain:.2f}).")
if bn: W(f"- Across the {len(bn)} `{arm}` asks: adding cells that arrived raised it by {min(bn.values()):.2f}–{max(bn.values()):.2f}.")
if cb: W(f"- 40-year main run (`CC_OFF`): type {cb['type_only']:.2f} → + parameters {cb['plus_params']:.2f} → + shocks {cb['plus_shocks']:.2f} → + cells that arrived {cb['plus_realized_cells']:.2f}; bodies that received zero cells: {pc(cb['frac_tanks_zero_cells'])}, none of which got a tumour.")
W(""); W("## How to check this guess later"); W("")
W(f"Run `{arm}` longer than {H // 12} years (same engine, `oro python`) and compare the tumour share with {pc(head)}. The guess is wrong if the curve settles outside {pc(q[0])}–{pc(q[2])}, or keeps rising past {pc(lims[-1])}.")
W(""); W("Caveats: geometric-tail extrapolation is a stated game rule, not a property the engine guarantees; years beyond 10 are outside the engine's calibration window; the push asks use assumed candidate effects.")
txt = "\n".join(L) + "\n"; open(os.path.join(OUT, "FORCED_GUESS.md"), "w").write(txt)
json.dump(dict(headline_limit=head, confidence=conf, spread=spread, iqr=iqr, sensitivity=sens, per_curve=rows, cell_split=cell, arm=arm), open(os.path.join(OUT, "forced_guess.json"), "w"), indent=1)
print(txt); print("FORCED_GUESS written", os.path.join(OUT, "FORCED_GUESS.md"))
