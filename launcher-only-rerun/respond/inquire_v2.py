#!/usr/bin/env python3
"""respond add-on, INQUIRE v2 ("ask it now, earlier, tomorrow, later; let it think again"). New file; existing files unchanged.
Poses the question through the unchanged engine only: wall.run_wall_tank(P(months=H), [type], k, ARMS[arm], design_mode,
start=, stop=, design_override=, tank_cls=). Each body is run once with no push (baseline) and once per ask, all on the same seed.
Asks differ in push timing, length and strength, plus a push-release-push ask. Outputs: out/inquire_v2.json (+ checkpoint).
Only scheduling is added: the repeat ask uses a subclass that moves the engine's own timing window (`win`) from the first push
window to the second; it calls the engine's unchanged wall_update. Limitation: the 'detach' channel (shedding) is set once per run
by run_wall_tank from start/stop, so in the repeat ask it applies in the first window only. Speculative modeling only."""
import os, sys, json, pickle, time, math, random
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCODE = os.path.join(ROOT, "model_snapshot", "oroboro-metastasis-wall", "code"); sys.path.insert(0, SCODE); os.chdir(SCODE)
OUT = os.environ.get("LO_OUT", os.path.join(ROOT, "out")); os.makedirs(OUT, exist_ok=True)
H = int(os.environ.get("INQ2_MONTHS", 960)); BLOCKS = 3; NSEED = int(os.environ.get("INQ2_SEEDS", 14)); K0 = 800000
ASKS = {  # name: (arm, design_mode, start, stop, strength, second window)
 "very_early_1_60":     ("CC_OFF", "max", 1, 61, 1.0, None),
 "earlier_61_120":      ("CC_OFF", "max", 61, 121, 1.0, None),
 "now_121_240":         ("CC_OFF", "max", 121, 241, 1.0, None),
 "tomorrow_241_360":    ("CC_OFF", "max", 241, 361, 1.0, None),
 "later_361_480":       ("CC_OFF", "max", 361, 481, 1.0, None),
 "much_later_601_720":  ("CC_OFF", "max", 601, 721, 1.0, None),
 "short_121_144":       ("CC_OFF", "max", 121, 145, 1.0, None),
 "long_121_360":        ("CC_OFF", "max", 121, 361, 1.0, None),
 "half_strength_121_240": ("CC_OFF", "max", 121, 241, 0.5, None),
 "random_mix_121_240":  ("CC_OFF", "joint", 121, 241, 1.0, None),
 "repeat_121_240_then_361_480": ("CC_OFF", "max", 121, 241, 1.0, (361, 481)),
 "ON_now_121_240":      ("CC_ON", "max", 121, 241, 1.0, None),
 "ON_tomorrow_241_360": ("CC_ON", "max", 241, 361, 1.0, None),
 "ON_repeat_121_240_then_361_480": ("CC_ON", "max", 121, 241, 1.0, (361, 481)),
}
ARMS_USED = sorted({v[0] for v in ASKS.values()})
_E = None
def _init():
    global _E
    import eco, mdb, wall, run_eco as RE; _E = (eco, mdb, wall, RE)
def half(design):
    return {i: dict(d, x=d["x"] * 0.5) for i, d in design.items()}
def repeat_cls(wall, w2):
    class RepeatTank(wall.WallTank):
        def wall_update(self, m):
            if m == w2[0]: self.win = w2          # second push: move the engine's own window; engine code unchanged
            return super().wall_update(m)
    return RepeatTank
def summ(r):
    tr = r["run"]["shade_tr"].sum(0).astype(np.int64); x = r["rows"][0]
    return dict(traj=r["traj"].astype(np.int32), tr=tr, shed=int(x["shed"]), overt=int(x["overt"]), recon=int(r["run"]["recon_fail"]))
def task(args):
    what, b, k = args; eco, mdb, wall, RE = _E; P = eco.load_base(); P["months"] = H; out = []
    for c in mdb.CAN:
        if what.startswith("BASE:"):
            r = wall.run_wall_tank(P, [c], k, RE.ARMS[what[5:]], "none")
        else:
            arm, mode, s, e, st, w2 = ASKS[what]
            kw = dict(start=s, stop=e)
            if st != 1.0: kw["design_override"] = half
            if w2: kw["tank_cls"] = repeat_cls(wall, w2)
            r = wall.run_wall_tank(P, [c], k, RE.ARMS[arm], mode, **kw)
        out.append(dict(what=what, block=b, k=k, cancer=c, **summ(r)))
    return args, out
def absorb(tr):
    P4 = tr[:4] / np.maximum(tr[:4].sum(1, keepdims=True), 1); v = tr[4] / max(tr[4].sum(), 1)
    for _ in range(20000): v = v @ P4
    return dict(zip(["dark", "quiet", "active", "overt"], [float(x) for x in v])), [n for i, n in enumerate(["dark", "quiet", "active", "overt"]) if P4[i, i] >= 0.9999]
def mcf_pair(y, typ, shed):
    from sklearn.linear_model import LogisticRegression
    if y.min() == y.max(): return None
    def mcf(X):
        lr = LogisticRegression(max_iter=3000, C=1e4).fit(X, y); p = np.clip(lr.predict_proba(X)[:, 1], 1e-9, 1 - 1e-9)
        ll = np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)); p0 = y.mean(); ll0 = len(y) * (p0 * math.log(p0) + (1 - p0) * math.log(1 - p0)); return float(1 - ll / ll0)
    return dict(type_only=mcf(typ), type_plus_cells=mcf(np.hstack([typ, np.log1p(shed)[:, None]])))
def main():
    from multiprocessing import Pool
    keys = [f"BASE:{a}" for a in ARMS_USED] + list(ASKS)
    tasks = [(w, b, K0 + 1000 * b + i) for w in keys for b in range(BLOCKS) for i in range(NSEED)]; random.Random(3).shuffle(tasks)
    CK = os.path.join(OUT, "inquire_v2_checkpoint.pkl"); res, done = [], set()
    if os.path.exists(CK): ck = pickle.load(open(CK, "rb")); res, done = ck["res"], ck["done"]; print("resuming", len(done), flush=True)
    todo = [t for t in tasks if t not in done]; t0 = time.time(); print(f"inquire_v2: {len(tasks)} tasks ({len(todo)} to do), {len(ASKS)} asks, horizon {H} months", flush=True)
    with Pool(int(os.environ.get("LO_WORKERS", 7)), initializer=_init) as pool:
        for i, (key, out) in enumerate(pool.imap_unordered(task, todo), 1):
            res += out; done.add(key)
            if i % 25 == 0 or i == len(todo):
                pickle.dump(dict(res=res, done=done), open(CK + ".tmp", "wb")); os.replace(CK + ".tmp", CK); print(f"  {len(done)}/{len(tasks)} t={time.time()-t0:.0f}s", flush=True)
    months = list(range(6, H + 1, 6)); ix = lambda m: months.index(m)
    def outcome(T): return dict(overt_any=T[:, :, 2] > 0, eliminated=(T[:, :, 2] == 0) & ((T[:, :, 1] + T[:, :, 5]) == 0), reservoir=(T[:, :, 1] + T[:, :, 5]) > 0)
    def keyed(w): return {(x["block"], x["k"], x["cancer"]): x for x in res if x["what"] == w}
    OUTJ = dict(horizon=H, blocks=BLOCKS, seeds_per_block=NSEED, months=months, asks={}, baselines={},
                query=dict(entry="oro python /workspace/launcher-only-rerun/job_v2  (ORO_STAGES=inquire_v2)",
                           call=f"wall.run_wall_tank(P(months={H}), [cancer], k, run_eco.ARMS[arm], design_mode, start=, stop=[, design_override=half][, tank_cls=RepeatTank])",
                           asks={n: dict(arm=v[0], design_mode=v[1], window=[v[2], v[3] - 1], strength=v[4], second_window=[v[5][0], v[5][1] - 1] if v[5] else None) for n, v in ASKS.items()}))
    import pandas as pd
    for a in ARMS_USED:
        Bk = keyed(f"BASE:{a}"); L = list(Bk.values()); T = np.stack([x["traj"] for x in L]); blk = np.array([x["block"] for x in L]); o = {}
        for nm, X in outcome(T).items():
            cv = X.mean(0); d = X[:, -1].astype(float) - X[:, ix(H - 120)].astype(float); se = d.std(ddof=1) / math.sqrt(len(d))
            o[nm] = dict(curve=[float(v) for v in cv], by_decade={f"y{m // 12}": float(cv[ix(m)]) for m in range(120, H + 1, 120)},
                         last_decade_change=float(d.mean()), ci95=[float(d.mean() - 1.96 * se), float(d.mean() + 1.96 * se)],
                         final_by_block=[float(X[blk == b, -1].mean()) for b in range(BLOCKS)])
        lim, ab = absorb(sum(x["tr"] for x in L)); y = np.array([int(x["overt"] > 0) for x in L]); typ = pd.get_dummies([x["cancer"] for x in L]).values.astype(float)
        o.update(n=len(L), cell_limit=lim, absorbing=ab, bottleneck=mcf_pair(y, typ, np.array([x["shed"] for x in L], float)), recon_fail=int(sum(x["recon"] for x in L)))
        OUTJ["baselines"][a] = o
    for n, v in ASKS.items():
        Bk = keyed(f"BASE:{v[0]}"); Qk = keyed(n); ks = sorted(set(Bk) & set(Qk))
        B = np.stack([Bk[q]["traj"] for q in ks]); Q = np.stack([Qk[q]["traj"] for q in ks]); blk = np.array([q[0] for q in ks])
        end_push = (v[5][1] - 1) if v[5] else v[3] - 1; ep = min(months, key=lambda m: abs(m - end_push)) if end_push >= 6 else 6
        o = dict(n_paired=len(ks), end_push_month=ep)
        for nm in ("overt_any", "eliminated", "reservoir"):
            xb = outcome(B)[nm].astype(float); xq = outcome(Q)[nm].astype(float); d = xq - xb; m = d.mean(0); se = d.std(0, ddof=1) / math.sqrt(len(d))
            pts = {}
            for lab, mm in (("end_of_push", ep), ("plus_10y", ep + 120), ("plus_20y", ep + 240), ("end", H)):
                if mm <= H:
                    j = ix(mm); pts[lab] = dict(month=mm, baseline=float(xb[:, j].mean()), asked=float(xq[:, j].mean()), diff=float(m[j]), ci95=[float(m[j] - 1.96 * se[j]), float(m[j] + 1.96 * se[j])],
                                                by_block=[float(d[blk == b, j].mean()) for b in range(BLOCKS)])
            closed = None
            for j in range(ix(ep), len(months)):
                if all(abs(m[jj]) <= 0.01 and m[jj] - 1.96 * se[jj] <= 0 <= m[jj] + 1.96 * se[jj] for jj in range(j, len(months))): closed = months[j]; break
            peak = int(np.argmax(np.abs(m))); o[nm] = dict(points=pts, closed_from_month=closed, peak_diff=float(m[peak]), peak_month=months[peak],
                                                       frac_bodies_differing_end=float((d[:, -1] != 0).mean()), diff_curve=[float(x) for x in m])
        L = [Qk[q] for q in ks]; lim, ab = absorb(sum(x["tr"] for x in L)); y = np.array([int(x["overt"] > 0) for x in L]); typ = pd.get_dummies([x["cancer"] for x in L]).values.astype(float)
        o.update(cell_limit=lim, absorbing=ab, bottleneck=mcf_pair(y, typ, np.array([x["shed"] for x in L], float)), recon_fail=int(sum(x["recon"] for x in L)))
        OUTJ["asks"][n] = o
    json.dump(OUTJ, open(os.path.join(OUT, "inquire_v2.json"), "w"), indent=1); print("INQUIRE_V2 written", len(ASKS), "asks")
if __name__ == "__main__": main()
