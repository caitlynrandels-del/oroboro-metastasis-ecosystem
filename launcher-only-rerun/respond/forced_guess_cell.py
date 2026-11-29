#!/usr/bin/env python3
"""FORCED GUESS (game mode), rule: 'the per-cell absorption split is the one quantity the engine settles on; bottleneck from pseudo-R2'.
Reads out/converged.json (guess source) and out/inquire_v2.json (check). Writes out/FORCED_GUESS.md. Engine numbers only; no clinical claims."""
import os, json
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
C = json.load(open(os.path.join(OUT, "converged.json"))); I = json.load(open(os.path.join(OUT, "inquire_v2.json")))
pc = lambda x: f"{100*x:.1f}%"; s = lambda a: C["arms"][a]["shade"]["limit_from_new_cell"]; b = C["bottleneck"]
L = []; W = L.append
W("# FORCED GUESS — to be checked later"); W("")
W("> **GUESS, forced by rule (game-design mode).** The engine's body-level tumour share did not settle in any arm, so this commits to one answer anyway. Speculative modeling only; no clinical or biological claims; not a forecast about real people.")
W(""); W("## Headline"); W("")
W(f"**Each arriving cancer cell ends up cleared {pc(s('C_OFF')['dark'])} / tumour {pc(s('C_OFF')['overt'])} of the time in the full ecosystem (`C_OFF`), and cleared {pc(s('ALL_OFF')['dark'])} / tumour {pc(s('ALL_OFF')['overt'])} with everything on (`ALL_OFF`). The bottleneck is the number of cells that arrive.**")
W(""); W("## Rule"); W("")
W("The per-cell absorption split is the one quantity the engine settles on; bottleneck from pseudo-R².")
W("- Split: long-run fate of a newly arrived cell, from the engine's own month-to-month cell-state transition counts (40-year main run, 5 seed blocks), followed to its fixed point.")
W(f"- Bottleneck: largest McFadden pseudo-R² gain for who has a tumour at 40 years. `C_OFF`: type {b['C_OFF']['type_only']:.2f} → + parameters {b['C_OFF']['plus_params']:.2f} → + shocks {b['C_OFF']['plus_shocks']:.2f} → + cells that arrived {b['C_OFF']['plus_realized_cells']:.2f}. Bodies with zero arriving cells ({pc(b['C_OFF']['frac_tanks_zero_cells'])}) never got a tumour.")
W(""); W("**Confidence: MEDIUM**: the split is a fixed point of the engine's own counts and the bottleneck held in every no-push arm. But the body-level share kept moving, and in the full-strength candidate arms the sampled parameters, not cell numbers, added the most pseudo-R².")
W(""); W("## Check against the multi-timing asks (80-year runs, `inquire_v2.json`)"); W("")
bl = I["baselines"]["CC_OFF"]; W(f"No-push `CC_OFF` at 80 years: cleared {pc(bl['cell_limit']['dark'])} / tumour {pc(bl['cell_limit']['overt'])} (40-year main run `CC_OFF`: {pc(s('CC_OFF')['dark'])} / {pc(s('CC_OFF')['overt'])}).")
W(""); W("| Ask | cleared / tumour per cell | cells-arrived pseudo-R² gain |"); W("|---|---|---|")
for n, o in I["asks"].items():
    g = o["bottleneck"]; W(f"| {n} | {pc(o['cell_limit']['dark'])} / {pc(o['cell_limit']['overt'])} | {(g['type_plus_cells'] - g['type_only']):.2f} |" if g else f"| {n} | {pc(o['cell_limit']['dark'])} / {pc(o['cell_limit']['overt'])} | — |")
txt = "\n".join(L) + "\n"; open(os.path.join(OUT, "FORCED_GUESS.md"), "w").write(txt); print(txt)
