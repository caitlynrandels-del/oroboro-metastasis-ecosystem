#!/usr/bin/env python3
"""'respond' add-on (read-only). Reads the launcher job's own outputs (out/converged.json, out/manifest.json, out/preflight.json)
and answers: "What should the result be, if there ever were one?" in plain words.
Every number printed is copied from those files. Fixed templates only; no external model; no clinical or biological claims.
It changes nothing else: it writes only out/RESPONSE.md and out/response.json."""
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.environ.get("LO_OUT", os.path.join(ROOT, "out"))
C = json.load(open(os.path.join(OUT, "converged.json"))); M = json.load(open(os.path.join(OUT, "manifest.json"))); PF = json.load(open(os.path.join(OUT, "preflight.json")))
A = C["arms"]; H = C["horizon"]; prev = H - 120
NAMES = {"A_OFF": "simple simultaneous update, no 3D coupling", "C_OFF": "full ecosystem", "C_ON": "full ecosystem + sponge",
         "CC_OFF": "full ecosystem + cilia carpet and strings", "CC_ON": "carpet + sponge", "D_OFF": "mixed tank (all five types in one body)",
         "Wmax_OFF": "carpet + every wall candidate at full strength", "Wmax_ON": "same + sponge",
         "ALL_OFF": "everything on at once (carpet, shocks, variability, layers, every wall candidate, archive ledger)", "ALL_ON": "everything on + sponge"}
def pc(x): return f"{100 * x:.1f}%"
def pp(x): return f"{100 * x:+.1f} points"
L = []; W = L.append
W("# The launcher's answer: what the result should be, if there ever were one")
W(""); W("Speculative modeling only. No clinical or biological claims. Every number below is read from the launcher job's own output files; the text is a fixed template.")
W("")
W(f"**How it was asked.** The Oroboro engine ran through `oro python` with all {M['n_arms']} arms at once (interleaved, not one after another), "
  f"{C['blocks']} independent seed blocks, and each simulated body run for {H} months ({H // 12} years) instead of 120, so we can see where it settles. "
  f"Preflight: the copy reproduced {PF['reproduce_original_120mo']['n_match']}/{PF['reproduce_original_120mo']['n']} original tanks exactly, and {PF['prefix_120_of_long_run']['n_match']}/{PF['prefix_120_of_long_run']['n']} long runs matched the original first 120 months.")
W("")
settled = {a: A[a]["overt_any"]["settled"] for a in A}; ns = sum(settled.values())
rising = [a for a in A if A[a]["overt_any"]["delta_last_window"] > 0.01]
W("## Short answer"); W("")
if ns == len(A):
    W(f"Yes, it settles. In all {len(A)} arms the share of bodies with a tumour changed by no more than 1 point over the last 10 simulated years.")
elif ns == 0:
    W(f"**There is no single settled result.** In none of the {len(A)} arms did the share of bodies with a tumour stop moving: it was still changing in the last 10 simulated years (years {prev // 12}–{H // 12}).")
else:
    W(f"**Only partly.** {ns} of {len(A)} arms settled (the tumour share moved by 1 point or less over years {prev // 12}–{H // 12}); {len(A) - ns} were still moving, {len(rising)} of them upward.")
_iq = os.path.join(OUT, "inquire.json")
if os.path.exists(_iq):
    _I = json.load(open(_iq))
    W(""); W("When asked directly (pushed with every wall candidate for 10 years, then released), the engine " + "; ".join(f"in `{a}` {o['verdict']}" for a, o in _I["arms"].items()) + ".")
W("")
key = [a for a in ("ALL_OFF", "ALL_ON", "C_OFF", "CC_OFF", "C_ON", "CC_ON", "D_OFF", "Wmax_OFF", "Wmax_ON", "A_OFF") if a in A]
W("## Where each main setup is heading"); W("")
W(f"| Setup | tumour share at 10 yr | at {prev // 12} yr (start of last window) | at {H // 12} yr | change over last 10 yr [95% CI] | settled? | spread across {C['blocks']} seed blocks (SD) |")
W("|---|---|---|---|---|---|---|")
for a in key:
    o = A[a]["overt_any"]; ci = o["delta_last_window_ci95"]
    W(f"| {NAMES.get(a, a)} (`{a}`) | {pc(o['m120'])} | {pc(o[f'm{prev}'])} | {pc(o[f'm{H}'])} | {pp(o['delta_last_window'])} [{100*ci[0]:+.1f}, {100*ci[1]:+.1f}] | {'yes' if o['settled'] else 'no'} | {100*o['final_block_sd']:.1f} points |")
W("")
for a in [x for x in ("ALL_OFF", "C_OFF") if x in A]:
    o = A[a]; ov, el, rs = o["overt_any"], o["eliminated"], o["reservoir"]
    W(f"- **{NAMES[a]}:** after {H // 12} years, {pc(ov[f'm{H}'])} of bodies have a tumour, {pc(rs[f'm{H}'])} still hold sleeping or sponge-held cells, and {pc(el[f'm{H}'])} are fully clear. "
      f"Over the last 10 years the tumour share moved {pp(ov['delta_last_window'])} ({'settled' if ov['settled'] else 'not settled'}); the clear share moved {pp(el['delta_last_window'])}.")
W("")
W("**Is it slowing down?** Change in the tumour share in each 10-year stretch (from the engine's own curve):"); W("")
W("| Setup | years 0–10 | 10–20 | 20–30 | 30–40 |"); W("|---|---|---|---|---|")
mo = C["months"]
for a in key:
    cv = A[a]["overt_any"]["curve"]; ixs = [mo.index(m) for m in (120, 240, 360, 480) if m in mo]; vals = [cv[ixs[0]]] + [cv[ixs[i]] - cv[ixs[i - 1]] for i in range(1, len(ixs))]
    W(f"| `{a}` | " + " | ".join(pp(v) for v in vals) + " |")
W("")
# inquiry (perturb -> restabilize -> read back)
IQ = os.path.join(OUT, "inquire.json")
if os.path.exists(IQ):
    I = json.load(open(IQ)); q = I["query"]
    W("## Inquiry: we pushed it and watched where it went back to"); W("")
    W(f"- **Entry point:** `{q['entry']}`"); W(f"- **Call:** `{q['call']}`"); W(f"- **Baseline:** {q['baseline']}"); W(f"- **Push:** {q['probe']}")
    W(f"- **Question:** {q['question']}"); W(f"- **Size:** {I['blocks']} seed blocks × {I['seeds_per_block']} seeds × 5 cancer types per setup, each body run twice (baseline and pushed) on the same seed."); W("")
    W("| Setup | outcome | before push (yr 10) | end of push (yr 20) | 10 yr after removal (yr 30) | end (yr 40) | bodies still different at end |"); W("|---|---|---|---|---|---|---|")
    for a, o in I["arms"].items():
        for nm, lab in (("overt_any", "tumour"), ("eliminated", "fully clear")):
            r = o[nm]; cell = lambda m: f"{pc(r[m]['baseline'])} → {pc(r[m]['probe'])} ({pp(r[m]['diff'])} [{100*r[m]['ci95'][0]:+.1f}, {100*r[m]['ci95'][1]:+.1f}])"
            W(f"| `{a}` | {lab} | {cell('m120')} | {cell('m240')} | {cell('m360')} | {cell('m' + str(I['horizon']))} | {pc(r['frac_bodies_differing_at_end'])} |")
    W(""); W("(Each cell: baseline → pushed (difference [95% CI]).)"); W("")
    for a, o in I["arms"].items():
        d = o["overt_any"]["m" + str(I["horizon"])]
        W(f"- **What it gave back (`{a}`):** {o['verdict']}. Tumour-share difference at the end: {pp(d['diff'])}; by seed block: " + ", ".join(pp(v) for v in d["diff_by_block"]) + f". Reconciliation failures: {o['recon_fail']}.")
    W("")
# shading fixed point
W("## The fixed point of the engine's own cell states"); W("")
for a in [x for x in ("ALL_OFF", "C_OFF", "C_ON") if x in A]:
    s = A[a]["shade"]; lim = s["limit_from_new_cell"]
    W(f"- `{a}`: using the engine's month-to-month cell-state counts, the states a cell can enter and never leave are: {', '.join(s['absorbing_bands']) or 'none'}. "
      f"Followed to the end, a newly arrived cell ends up dark (cleared) {pc(lim['dark'])}, quiet {pc(lim['quiet'])}, active {pc(lim['active'])}, overt {pc(lim['overt'])}.")
W("")
for a in [x for x in ("ALL_OFF", "C_OFF", "C_ON") if x in A]:
    ab = A[a]["shade"]["absorbing_bands"]
    if set(ab) == {"dark", "overt"}: W(f"- Read plainly (`{a}`): each single cell's fate settles, into either cleared or tumour.")
    elif ab == ["overt"]: W(f"- Read plainly (`{a}`): in the engine's counts, cleared ('dark') cells can come back here, so the only state a cell never leaves is tumour; followed far enough, the per-cell chain ends there.")
    else: W(f"- Read plainly (`{a}`): permanent states found: {', '.join(ab) or 'none'}.")
W("- Settling of single cells is not the same as the whole body settling: the body-level tumour share in the table above is what tells you whether there is one final result.")
W("")
B = C.get("bottleneck", {})
W("## Bottleneck (single biggest limiting factor)"); W("")
if B:
    gains = []
    for a, b in B.items():
        if "plus_realized_cells" not in b: continue
        steps = {"cancer type": b["type_only"], "all sampled parameters": b["plus_params"] - b["type_only"], "shocks": b["plus_shocks"] - b["plus_params"], "number of cells that actually arrived": b["plus_realized_cells"] - b["plus_shocks"]}
        top = max(steps, key=steps.get); gains.append((a, top, b))
    tops = {t for _, t, _ in gains}
    if len(tops) == 1:
        W(f"In every arm checked ({', '.join(a for a, _, _ in gains)}), the factor that explained the most was **{tops.pop()}**.")
    else:
        W("The biggest factor differed by arm: " + "; ".join(f"`{a}`: {t}" for a, t, _ in gains) + ".")
    W(""); W("| Arm | type only | + all parameters | + shocks | + cells that arrived | bodies with zero cells | tumour share if zero cells / if any |"); W("|---|---|---|---|---|---|---|")
    for a, t, b in gains:
        W(f"| `{a}` | {b['type_only']:.2f} | {b['plus_params']:.2f} | {b['plus_shocks']:.2f} | {b['plus_realized_cells']:.2f} | {pc(b['frac_tanks_zero_cells'])} | {pc(b['p_overt_if_zero_cells'] or 0)} / {pc(b['p_overt_if_cells'] or 0)} |")
    W(""); W(f"(Values are McFadden pseudo-R² for whether a body has a tumour at {H // 12} years, same recipe as the original analysis.)")
W("")
W("## How sure the launcher is"); W("")
sds = [A[a]["overt_any"]["final_block_sd"] for a in A if A[a]["overt_any"]["final_block_sd"] is not None]
rf = sum(A[a]["recon_fail_total"] for a in A); rc = sum(A[a]["recon_checks_total"] for a in A)
W(f"- Seed stability: across {C['blocks']} independent seed blocks, the final tumour share varied by a median SD of {100*sorted(sds)[len(sds)//2]:.1f} points (largest {100*max(sds):.1f}) across the {len(sds)} arms.")
W(f"- Bookkeeping: {rc:,} monthly reconciliation checks, {rf} failures.")
W(f"- Inputs: {len(M['required_inputs']) - len(M['missing'])}/{len(M['required_inputs'])} engine input files present; not read by any engine code: {', '.join(u['file'].split('/')[-1] for u in M['present_but_unused']) or 'none'}.")
W("- The launcher (`oro`) itself has no prediction logic; it only runs the job. This answer is what the Oroboro engine's own dynamics settle into (or fail to settle into) when run long. It is not a forecast about real people.")
txt = "\n".join(L) + "\n"
open(os.path.join(OUT, "RESPONSE.md"), "w").write(txt)
json.dump(dict(settled_arms=ns, n_arms=len(A), rising_arms=rising, source_files=["out/converged.json", "out/manifest.json", "out/preflight.json"]), open(os.path.join(OUT, "response.json"), "w"), indent=1)
print(txt); print("RESPONSE written", os.path.join(OUT, "RESPONSE.md"))
