#!/usr/bin/env python3
"""respond add-on v2 (read-only). Reads out/inquire_v2.json (and out/converged.json, out/inquire.json if present) and writes
out/RESPONSE_v2.md: what is common across every ask and what depends on timing. Fixed templates; every number copied from those
files; no external model; no clinical claims. Writes only out/RESPONSE_v2.md and out/response_v2.json."""
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.environ.get("LO_OUT", os.path.join(ROOT, "out"))
I = json.load(open(os.path.join(OUT, "inquire_v2.json"))); H = I["horizon"]; Y = H // 12; A = I["asks"]; BL = I["baselines"]; Q = I["query"]
V1 = json.load(open(os.path.join(OUT, "inquire.json"))) if os.path.exists(os.path.join(OUT, "inquire.json")) else None
pc = lambda x: f"{100 * x:.1f}%"; pp = lambda x: f"{100 * x:+.1f}"; ci = lambda c: f"[{100*c[0]:+.1f}, {100*c[1]:+.1f}]"
L = []; W = L.append
W("# The launcher's answer, v2: asked now, earlier, tomorrow, later, and again"); W("")
W("Speculative modeling only. No clinical or biological claims. Every number is read from `out/inquire_v2.json` (and `out/inquire.json` for the first ask); text is a fixed template. 'Points' = percentage points.")
W(""); W("## How it was asked"); W("")
W(f"- Entry point: `{Q['entry']}`"); W(f"- Call: `{Q['call']}`")
W(f"- Each body was run once with no push (baseline) and once per ask, on the same seed: {I['blocks']} seed blocks × {I['seeds_per_block']} seeds × 5 cancer types = {next(iter(A.values()))['n_paired']} paired bodies per ask; every body runs {H} months ({Y} years).")
W("- The push in every ask is the engine's existing wall candidates ('max' = all 24 at full strength; 'joint' = the original random half-mix), present only inside the window, then removed."); W("")
W("| Ask | setup | push window (months) | strength | second push |"); W("|---|---|---|---|---|")
for n, q in Q["asks"].items(): W(f"| {n} | {q['arm']} | {q['window'][0]}–{q['window'][1]} | {'random mix' if q['design_mode']=='joint' else q['strength']} | {('%d–%d' % tuple(q['second_window'])) if q['second_window'] else '—'} |")
W(""); W(f"## Thinking longer: the no-push baseline out to {Y} years"); W("")
for a, b in BL.items():
    o = b["overt_any"]; s = abs(o["last_decade_change"]) <= 0.01 and max(abs(x) for x in o["ci95"]) <= 0.02
    W(f"- `{a}` tumour share by decade: " + ", ".join(f"{k[1:]} yr {pc(v)}" for k, v in o["by_decade"].items()) + f". Last decade change {pp(o['last_decade_change'])} points {ci(o['ci95'])} → {'settled' if s else 'still moving'}. Final share by seed block: " + ", ".join(pc(x) for x in o["final_by_block"]) + ".")
W("")
W("## Each ask: tumour share, asked minus baseline (points, 95% CI)"); W("")
W(f"| Ask | at end of push | +10 yr | +20 yr | at {Y} yr | gap closed from month | bodies still different at {Y} yr |"); W("|---|---|---|---|---|---|---|")
def cell(p, k): return f"{pp(p[k]['diff'])} {ci(p[k]['ci95'])}" if k in p else "—"
for n, o in A.items():
    p = o["overt_any"]["points"]; W(f"| {n} | {cell(p,'end_of_push')} | {cell(p,'plus_10y')} | {cell(p,'plus_20y')} | {cell(p,'end')} | {o['overt_any']['closed_from_month'] or 'not closed'} | {pc(o['overt_any']['frac_bodies_differing_end'])} |")
W("")
W("Fully-clear share, asked minus baseline:"); W("")
W(f"| Ask | at end of push | +10 yr | at {Y} yr |"); W("|---|---|---|---|")
for n, o in A.items():
    p = o["eliminated"]["points"]; W(f"| {n} | {cell(p,'end_of_push')} | {cell(p,'plus_10y')} | {cell(p,'end')} |")
W("")
# ---- common across asks
W("## What is common across every ask"); W("")
ends = {n: o["overt_any"]["points"]["end"] for n, o in A.items() if "end" in o["overt_any"]["points"]}
lower = [n for n, e in ends.items() if e["ci95"][1] < 0]; zero = [n for n, e in ends.items() if e["ci95"][0] <= 0 <= e["ci95"][1]]; higher = [n for n, e in ends.items() if e["ci95"][0] > 0]
W(f"- **Direction.** At {Y} years the tumour share was lower than baseline in {len(lower)} of {len(ends)} asks, not distinguishable from baseline in {len(zero)}" + (f" ({', '.join(zero)})" if zero else "") + f", and higher in {len(higher)}" + (f" ({', '.join(higher)})" if higher else "") + ".")
closed = [n for n, o in A.items() if o["overt_any"]["closed_from_month"]]
W(f"- **Does it go back?** The tumour-share gap closed (within 1 point and the CI covering 0 for the rest of the run) in {len(closed)} of {len(A)} asks" + (f": {', '.join(f'{n} (from month {A[n]['overt_any']['closed_from_month']})' for n in closed)}" if closed else "") + ".")
lims = {n: o["cell_limit"]["overt"] for n, o in A.items()}; bl = {a: b["cell_limit"]["overt"] for a, b in BL.items()}
for a in BL:
    sub = {n: v for n, v in lims.items() if Q["asks"][n]["arm"] == a}
    if sub: W(f"- **Per-cell split (`{a}`).** From the engine's month-to-month cell-state counts, a new cell's long-run chance of ending as a tumour was {pc(bl[a])} with no push and {pc(min(sub.values()))}–{pc(max(sub.values()))} across the {len(sub)} asks (permanent states with no push: {', '.join(BL[a]['absorbing'])}).")
bn = {n: o["bottleneck"] for n, o in A.items() if o["bottleneck"]}
if bn:
    g = {n: b["type_plus_cells"] - b["type_only"] for n, b in bn.items()}
    W(f"- **Bottleneck.** Adding the number of cells that actually arrived raised the explained share of who gets a tumour (McFadden pseudo-R²) by {min(g.values()):.2f}–{max(g.values()):.2f} across the {len(g)} asks with any tumours (no-push: " + ", ".join(f"`{a}` {b['bottleneck']['type_plus_cells'] - b['bottleneck']['type_only']:.2f}" for a, b in BL.items() if b['bottleneck']) + "). Cancer type alone: " + f"{min(b['type_only'] for b in bn.values()):.2f}–{max(b['type_only'] for b in bn.values()):.2f}.")
rf = sum(o["recon_fail"] for o in A.values()) + sum(b["recon_fail"] for b in BL.values()); W(f"- **Bookkeeping.** Reconciliation failures across all asks and baselines: {rf}.")
W("")
W("## What depends on timing"); W("")
tim = [n for n in ("very_early_1_60", "earlier_61_120", "now_121_240", "tomorrow_241_360", "later_361_480", "much_later_601_720") if n in A]
W(f"| Ask (CC_OFF, full strength, 5–10 yr push) | biggest gap (month) | at end of push | at {Y} yr |"); W("|---|---|---|---|")
for n in tim:
    o = A[n]["overt_any"]; W(f"| {n} | {pp(o['peak_diff'])} (m{o['peak_month']}) | {cell(o['points'],'end_of_push')} | {cell(o['points'],'end')} |")
W("")
for grp, names in (("Length", ["short_121_144", "now_121_240", "long_121_360"]), ("Strength", ["half_strength_121_240", "random_mix_121_240", "now_121_240"]), ("Push, release, push again", ["now_121_240", "repeat_121_240_then_361_480"]), ("Sponge on", ["ON_now_121_240", "ON_tomorrow_241_360", "ON_repeat_121_240_then_361_480"])):
    xs = [n for n in names if n in A]
    if xs: W(f"- **{grp}:** " + "; ".join(f"{n}: {pp(A[n]['overt_any']['points']['end']['diff'])} points at {Y} yr (peak {pp(A[n]['overt_any']['peak_diff'])} at m{A[n]['overt_any']['peak_month']})" for n in xs if 'end' in A[n]['overt_any']['points']) + ".")
W("")
if V1:
    o = V1["arms"].get("CC_OFF", {}).get("overt_any", {}); m = o.get(f"m{V1['horizon']}")
    if m: W(f"- **Same ask, earlier run (different seeds, 40-yr horizon):** 'now' push in CC_OFF left the tumour share {pp(m['diff'])} points {ci(m['ci95'])} at 40 years; this run's 'now' ask at 40 yr: " + (lambda c: f"{pp(c[I['months'].index(480)])} points" if 480 in I['months'] else "n/a")(A['now_121_240']['overt_any']['diff_curve']) + ".")
W("")
W("## Stability across seed blocks"); W("")
W(f"| Ask | tumour gap at {Y} yr by block |"); W("|---|---|")
for n, o in A.items():
    p = o["overt_any"]["points"]
    if "end" in p: W(f"| {n} | " + ", ".join(pp(x) for x in p["end"]["by_block"]) + " |")
W("")
W("## Caveats"); W("")
W(f"- {Y} years is far beyond the engine's 10-year calibration window; long-horizon values show the engine's own dynamics, not anything measured.")
W("- The push uses the engine's assumed candidate effects (one weak prior per channel), not effect sizes from any study.")
W("- In the push-release-push asks, the shedding ('detach') channel is set once per run by the engine, so it applies in the first push window only; all other channels apply in both windows.")
W(f"- {I['blocks']} seed blocks of {I['seeds_per_block']} seeds per type is a modest sample; CIs are shown for every gap.")
W("- `oro` itself only runs the job; the answers are the Oroboro engine's dynamics. Not a forecast about real people.")
txt = "\n".join(L) + "\n"; open(os.path.join(OUT, "RESPONSE_v2.md"), "w").write(txt)
json.dump(dict(lower=lower, not_distinguishable=zero, higher=higher, closed=closed, source="out/inquire_v2.json"), open(os.path.join(OUT, "response_v2.json"), "w"), indent=1)
print(txt); print("RESPONSE_v2 written", os.path.join(OUT, "RESPONSE_v2.md"))
