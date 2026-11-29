#!/usr/bin/env python3
"""respond add-on, INQUIRE step (read-only toward all existing code). The launcher has no answer output of its own, so this
poses the question as a probe through existing entry points only:
  `oro python job` -> stage 'inquire' -> wall.run_wall_tank(P, [type], k, arm, design_mode, start=, stop=)   (unchanged engine)
The probe: run each body twice on the same seed. Baseline = no candidates ('none'). Probe = every existing wall candidate at full
strength ('max'), present ONLY in months [P_START, P_STOP) (the engine's existing timing-window knob), then withdrawn.
Then let it run to month HORIZON and read back whether the body returns to the baseline state (restabilizes to the same place)
or stays shifted. No new model logic; this file chooses inputs and compares the engine's outputs. Checkpointed.
Speculative modeling only; no clinical claims."""
import os, sys, json, pickle, time, math, random
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCODE = os.path.join(ROOT, "model_snapshot", "oroboro-metastasis-wall", "code"); sys.path.insert(0, SCODE); os.chdir(SCODE)
OUT = os.environ.get("LO_OUT", os.path.join(ROOT, "out")); os.makedirs(OUT, exist_ok=True)
H = int(os.environ.get("LO_MONTHS", 480)); P_START, P_STOP = 121, 241; BLOCKS = 3; NSEED = int(os.environ.get("INQ_SEEDS", 30)); K0 = 700000
QUERY = dict(entry="oro python /workspace/launcher-only-rerun/job  (ORO_STAGES=inquire)",
             call=f"wall.run_wall_tank(P(months={H}), [cancer], k, run_eco.ARMS[arm], design_mode, start={P_START}, stop={P_STOP})",
             baseline="design_mode='none' (no candidates; same seed, same parameter draws, same shock schedule)",
             probe=f"design_mode='max' (all {{n}} wall candidates included at full strength) present only in months {P_START}-{P_STOP - 1}, then withdrawn",
             arms=["CC_OFF", "CC_ON"], question="After the push is removed, does the body go back to where it would have been (one attractor) or stay somewhere new?")
_E = None
def _init():
    global _E
    import eco, mdb, wall, run_eco as RE; _E = (eco, mdb, wall, RE)
def task(args):
    arm, b, k = args; eco, mdb, wall, RE = _E; P = eco.load_base(); P["months"] = H; out = []
    for c in mdb.CAN:
        r0 = wall.run_wall_tank(P, [c], k, RE.ARMS[arm], "none", start=P_START, stop=P_STOP)
        r1 = wall.run_wall_tank(P, [c], k, RE.ARMS[arm], "max", start=P_START, stop=P_STOP)
        out.append(dict(arm=arm, block=b, k=k, cancer=c, base=r0["traj"].astype(np.int32), probe=r1["traj"].astype(np.int32),
                        recon=r0["run"]["recon_fail"] + r1["run"]["recon_fail"]))
    return args, out
def main():
    from multiprocessing import Pool
    import wall; QUERY["probe"] = QUERY["probe"].format(n=len(wall.CID)); QUERY["candidates"] = wall.CID
    tasks = [(a, b, K0 + 1000 * b + i) for a in QUERY["arms"] for b in range(BLOCKS) for i in range(NSEED)]; random.Random(2).shuffle(tasks)
    CK = os.path.join(OUT, "inquire_checkpoint.pkl"); res, done = [], set()
    if os.path.exists(CK): ck = pickle.load(open(CK, "rb")); res, done = ck["res"], ck["done"]; print("resuming", len(done), flush=True)
    todo = [t for t in tasks if t not in done]; t0 = time.time(); print(f"inquire: {len(tasks)} paired tasks ({len(todo)} to do)", flush=True)
    with Pool(int(os.environ.get("LO_WORKERS", 7)), initializer=_init) as pool:
        for i, (key, out) in enumerate(pool.imap_unordered(task, todo), 1):
            res += out; done.add(key)
            if i % 20 == 0 or i == len(todo):
                pickle.dump(dict(res=res, done=done), open(CK + ".tmp", "wb")); os.replace(CK + ".tmp", CK); print(f"  {len(done)}/{len(tasks)} t={time.time()-t0:.0f}s", flush=True)
    months = np.arange(6, H + 1, 6); ix = {m: int(np.where(months == m)[0][0]) for m in (120, 240, 360, H)}
    ANS = dict(query=QUERY, horizon=H, blocks=BLOCKS, seeds_per_block=NSEED, arms={})
    for arm in QUERY["arms"]:
        R = [x for x in res if x["arm"] == arm]; B = np.stack([x["base"] for x in R]); Q = np.stack([x["probe"] for x in R]); blk = np.array([x["block"] for x in R])
        o = dict(n_paired_bodies=len(R), recon_fail=int(sum(x["recon"] for x in R)))
        for nm, f in (("overt_any", lambda T: T[:, :, 2] > 0), ("reservoir", lambda T: (T[:, :, 1] + T[:, :, 5]) > 0), ("eliminated", lambda T: (T[:, :, 2] == 0) & ((T[:, :, 1] + T[:, :, 5]) == 0))):
            xb, xq = f(B).astype(float), f(Q).astype(float); d = xq - xb; row = {}
            for m, j in ix.items():
                dm = d[:, j]; se = dm.std(ddof=1) / math.sqrt(len(dm)) if len(dm) > 1 else float("nan")
                row[f"m{m}"] = dict(baseline=float(xb[:, j].mean()), probe=float(xq[:, j].mean()), diff=float(dm.mean()), ci95=[float(dm.mean() - 1.96 * se), float(dm.mean() + 1.96 * se)],
                                    diff_by_block=[float(dm[blk == b].mean()) for b in range(BLOCKS)])
            row["frac_bodies_differing_at_end"] = float((d[:, -1] != 0).mean())
            row["diff_curve"] = [float(v) for v in d.mean(0)]
            o[nm] = row
        o["mean_overt_cells"] = {f"m{m}": dict(baseline=float(B[:, j, 2].mean()), probe=float(Q[:, j, 2].mean())) for m, j in ix.items()}
        e = o["overt_any"][f"m{H}"]; p = o["overt_any"]["m240"]
        o["verdict"] = ("returned to baseline (single attractor)" if e["ci95"][0] <= 0 <= e["ci95"][1] and abs(e["diff"]) <= 0.01 else
                        "stayed shifted after the push was removed (no single attractor; history-dependent)") if p["diff"] != 0 else "the push had no measurable effect"
        ANS["arms"][arm] = o
    json.dump(ANS, open(os.path.join(OUT, "inquire.json"), "w"), indent=1); print("INQUIRE written", json.dumps({a: v["verdict"] for a, v in ANS["arms"].items()}))
if __name__ == "__main__": main()
