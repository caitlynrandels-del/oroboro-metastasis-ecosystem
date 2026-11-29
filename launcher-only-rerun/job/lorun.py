#!/usr/bin/env python3
"""Launcher-only rerun stages (called by main.py, which `oro python` runs).
Uses ONLY the existing Oroboro metastasis engine (eco.py / wall.py / ledger.py, unchanged copies in ../model_snapshot,
byte-checked against the originals). No new model logic: this file only chooses arms, seeds and the run length (months),
collects the engine's own outputs, and summarises them. Speculative modeling only; no clinical or biological claims."""
import os, sys, json, time, copy, glob, hashlib, pickle, math, random, builtins
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, ".."))
SNAP = os.path.join(ROOT, "model_snapshot"); SCODE = os.path.join(SNAP, "oroboro-metastasis-wall", "code")
OUT = os.environ.get("LO_OUT", os.path.join(ROOT, "out")); os.makedirs(OUT, exist_ok=True)
ORIG = {"oroboro-metastasis-wall": "/workspace/oroboro-metastasis-wall", "oroboro-multidb-sim-v4": "/workspace/oroboro-multidb-sim-v4"}
BIO = "/workspace/oroboro-metastasis-ecosystem-bio"; SCH = "/workspace/oroboro-metastasis-ecosystem"
sys.path.insert(0, SCODE); os.chdir(SCODE)
HORIZON = int(os.environ.get("LO_MONTHS", 480)); BLOCKS = int(os.environ.get("LO_BLOCKS", 5)); K0 = 600000
SCALE = float(os.environ.get("LO_SCALE", 1.0))
HEADLINE = ["A_OFF", "C_OFF", "C_ON", "CC_OFF", "CC_ON", "D_OFF", "Wmax_OFF", "Wmax_ON", "ALL_OFF", "ALL_ON"]
def J(o, f): json.dump(o, open(os.path.join(OUT, f), "w"), indent=1, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x))
def sha(f): return hashlib.sha256(open(f, "rb").read()).hexdigest()

def load_engine():
    import eco, mdb, run_eco as RE, wall, ledger
    return eco, mdb, RE, wall, ledger

def arms_table(RE):
    A = {a: dict(kind="eco", cfg=RE.ARMS[a]) for a in RE.ARMS}          # all 34 engine arms
    for sp in ("OFF", "ON"):                                               # wall / ledger engine paths (same configs run_wall/run_ledger use)
        A[f"Wjoint_{sp}"] = dict(kind="wall", mode="joint", cfg=RE.ARMS[f"CC_{sp}"])
        A[f"Wmax_{sp}"] = dict(kind="wall", mode="max", cfg=RE.ARMS[f"CC_{sp}"])
        A[f"LW_{sp}"] = dict(kind="ledger", mode="none", cfg=RE.ARMS[f"CC_{sp}"])
        A[f"ALL_{sp}"] = dict(kind="ledger", mode="max", cfg=RE.ARMS[f"CC_{sp}"])   # everything on at once: carpet+strings, shocks, variability, layers, all wall candidates at full strength, ledger coupling
    return A

def nseeds(a, cfg):
    if a.startswith("Cas_"): n = 6
    elif a in HEADLINE: n = 40
    else: n = 16
    return max(2, int(round(n * SCALE)))

def one(eco, mdb, wall, ledger, A, P, lin, k):
    mode = A["cfg"].get("mode", "sync")
    if A["kind"] == "eco": return eco.run_tank(P, lin, k, A["cfg"], mode=mode)
    if A["kind"] == "wall": return wall.run_wall_tank(P, lin, k, A["cfg"], A["mode"])
    return ledger.run(P, lin, k, A["cfg"], A["mode"], coupling_on=True)

# ------------------------------------------------------------------ preflight
def preflight():
    eco, mdb, RE, wall, ledger = load_engine(); rep = dict(hash_mismatch=[], files_checked=0)
    for d, o in ORIG.items():
        for f in sorted(glob.glob(os.path.join(SNAP, d, "**", "*"), recursive=True)):
            r = os.path.relpath(f, os.path.join(SNAP, d))
            if os.path.isdir(f) or "__pycache__" in r or r.startswith("data/runs"): continue
            rep["files_checked"] += 1
            if not os.path.exists(os.path.join(o, r)) or sha(f) != sha(os.path.join(o, r)): rep["hash_mismatch"].append(f"{d}/{r}")
    import pandas as pd
    rows = pd.read_csv(os.path.join(BIO, "data", "eco_rows_all_arms.csv.gz"), usecols=["arm", "cancer", "k", "shed", "overt", "dorm_alive", "sponge_alive", "cleared"])
    P = eco.load_base(); P480 = copy.deepcopy(P); P480["months"] = HORIZON; repro = []; prefix = []
    for arm in ("C_OFF", "CC_OFF", "C_ON"):
        for c in mdb.CAN:
            for k in (0, 1):
                r = eco.run_tank(P, [c], k, RE.ARMS[arm]); x = r["rows"][0]
                o = rows[(rows.arm == arm) & (rows.cancer == c) & (rows.k == k)]
                if len(o):
                    o = o.iloc[0]; ok = all(int(o[q]) == int(x[q]) for q in ("shed", "overt", "dorm_alive", "sponge_alive", "cleared"))
                    repro.append(dict(arm=arm, cancer=c, k=k, match=bool(ok)))
                rl = eco.run_tank(P480, [c], k, RE.ARMS[arm])
                prefix.append(dict(arm=arm, cancer=c, k=k, match=bool(np.array_equal(rl["traj"][:20], r["traj"][:20]))))
    rep["reproduce_original_120mo"] = dict(n=len(repro), n_match=sum(r["match"] for r in repro), detail=repro)
    rep["prefix_120_of_long_run"] = dict(n=len(prefix), n_match=sum(r["match"] for r in prefix))
    rep["PASS"] = (not rep["hash_mismatch"]) and rep["reproduce_original_120mo"]["n_match"] == len(repro) and len(repro) > 0
    J(rep, "preflight.json"); print("PREFLIGHT", "PASS" if rep["PASS"] else "FAIL", "files", rep["files_checked"], "mismatch", len(rep["hash_mismatch"]),
                                     "repro", rep["reproduce_original_120mo"]["n_match"], "/", len(repro), "prefix", rep["prefix_120_of_long_run"]["n_match"], "/", len(prefix))
    if not rep["PASS"]: sys.exit(2)

# ------------------------------------------------------------------ manifest (what the engine needs vs what was supplied)
def manifest():
    opened = set(); _open = builtins.open
    def tracer(f, *a, **k):
        try: opened.add(os.path.abspath(f))
        except Exception: pass
        return _open(f, *a, **k)
    builtins.open = tracer
    eco, mdb, RE, wall, ledger = load_engine()
    P = eco.load_base(); A = arms_table(RE)
    for a in ("CC_ON", "D_OFF"): one(eco, mdb, wall, ledger, A[a], P, ["Lung"], 0)
    one(eco, mdb, wall, ledger, A["ALL_ON"], P, ["Lung"], 0)
    builtins.open = _open
    opened = sorted(p for p in opened if p.startswith(SNAP))
    req = [  # inputs the engine itself consumes
        ("v4 calibration (params_calibrated.json)", "oroboro-multidb-sim-v4/params_calibrated.json"),
        ("public targets (targets.json)", "oroboro-multidb-sim-v4/data/targets/targets.json"),
        ("sourced organ properties (O2, flow, stiffness, capillary, immune)", "oroboro-metastasis-wall/params/organ_properties.json"),
        ("tuned bio couplings", "oroboro-metastasis-wall/params/bio_couplings_tuned.json"),
        ("wall candidates (traditional medicines, elements, astronomy analogs, pop-ups)", "oroboro-metastasis-wall/params/candidates_spec.json5"),
        ("periodic-table properties", "oroboro-metastasis-wall/sources/pubchem_periodictable.csv"),
        ("ledger (archive) parameters", "oroboro-metastasis-wall/params/ledger.json5"),
        ("extra-arms hook", "oroboro-metastasis-wall/params/extra_arms.json5"),
        ("predator layer params", "oroboro-metastasis-wall/params/predator.json5"),
        ("predator arms", "oroboro-metastasis-wall/params/predator_arms.json5")]
    items = []
    for name, rel in req:
        f = os.path.join(SNAP, rel); items.append(dict(input=name, file=rel, present=os.path.exists(f), read_by_engine_in_this_run=f in opened))
    import layers as LY, sponge as SPM, cilia as CIL
    code_inputs = dict(ECO_DEFAULT=eco.ECO_DEFAULT, SHOCK_DEFAULT=eco.SHOCK_DEFAULT, VAR_DEFAULT=eco.VAR_DEFAULT, SHADE_CUTS=eco.SHADE_CUTS,
                       layers=list(LY.DEFAULTS), sponge_DEFAULT_BIO=SPM.DEFAULT_BIO, cilia_CIL_DEFAULT=CIL.CIL_DEFAULT,
                       levy_weights=P.get("levy_weights"), dormancy=P.get("dormancy"), homeostasis=P.get("homeostasis"), salience=P.get("salience"),
                       rates=dict(shed_rate=P["shed_rate"], circ_clear_p=P["circ_clear_p"], dorm_clear_p=P["dorm_clear_p"], arrest_p=P["arrest_p"], exit_p=P["exit_p"], col_accept=P["col_accept"]))
    arms = {a: dict(kind=v["kind"], mode=v.get("mode"), desc=v["cfg"].get("desc", ""), seeds_per_type_per_block=nseeds(a, v["cfg"])) for a, v in A.items()}
    # prior results / encodings: outputs of earlier runs; the engine's dynamics take parameters, not results
    res = []
    for base, tag in ((BIO, "bio"), (SCH, "schematic"), ("/workspace/oroboro-metastasis-wall", "wall"), ("/workspace/oroboro-multidb-sim-v4", "v4")):
        for pat in ("data/analysis/*.csv", "data/analysis/*.json", "midi/*.mid", "midi/*.json", "midi/*_states.txt", "RESULTS_SUMMARY.md"):
            for f in sorted(glob.glob(os.path.join(base, pat))):
                use = "read by respond add-on as 120-month reference" if f.endswith("arm_summary.csv") and tag in ("bio", "schematic") else \
                      ("encoding of earlier outputs (MIDI / bit-string); not an engine input" if "/midi/" in f else "earlier output; not an engine input")
                res.append(dict(run=tag, file=os.path.relpath(f, "/workspace"), use=use))
    missing = [i for i in items if not i["present"]]; unused = [i for i in items if i["present"] and not i["read_by_engine_in_this_run"]]
    man = dict(engine_files_opened=[os.path.relpath(p, SNAP) for p in opened], required_inputs=items, code_level_inputs=code_inputs, arms=arms,
               n_arms=len(arms), horizon_months=HORIZON, blocks=BLOCKS, prior_results=res,
               missing=missing, present_but_unused=unused,
               launcher_inputs=dict(oro="oro has no scientific input schema: it only detects the entry type (HTML / Python / Swift) and runs it. "
                                    "Its only inputs are a path and CLI flags (python, serve, vision, doctor, deploy, --dry-run...). It has no plugin or stage hook; "
                                    "the stage hook used here is the job's own main.py (ORO_STAGES), as in the earlier eco-bio and wall jobs."))
    J(man, "manifest.json"); print("MANIFEST written: required", len(items), "missing", len(missing), "present_but_unused", [u["file"] for u in unused], "arms", len(arms))

# ------------------------------------------------------------------ concurrent runs
_E = None
def _init():
    global _E; _E = load_engine()
def task(args):
    a, b, ks = args; eco, mdb, RE, wall, ledger = _E; A = arms_table(RE)[a]
    P = eco.load_base(); P["months"] = HORIZON; out = []; tr = None
    pcols = ["R_circ", "R_dorm", "vt", "col_accept", "shed_mult", "exit_mult", "rest_load", "homing", "k_arrival", "k_wake", "crowd_k", "imm_exh"]
    for k in ks:
        groups = [list(mdb.CAN)] if A["cfg"].get("mixed") else [[c] for c in mdb.CAN]
        for lin in groups:
            r = one(eco, mdb, wall, ledger, A, P, lin, k); ru = r["run"]
            tr = ru["shade_tr"].astype(np.int64) if tr is None else tr + ru["shade_tr"]
            out.append(dict(arm=a, block=b, k=k, tank="MIXED" if len(lin) > 1 else lin[0], traj=r["traj"].astype(np.int32),
                            rows=[{q: x[q] for q in ("cancer", "shed", "overt", "dorm_alive", "sponge_alive", "cleared", "lost", "overt_org", "first_overt_month", "first_overt_organ")} for x in r["rows"]],
                            params={q: r["params"].get(q) for q in pcols}, shocks={q: ru.get(f"shock_{q}", 0) for q in eco.SHOCK_DEFAULT["types"]},
                            recon_fail=ru["recon_fail"], recon_checks=ru["recon_checks"], shade_bad=ru["shade_recon_bad"], torch=ru["torch_corr"]))
    return a, out, tr

def task_k(args):
    a, out, tr = task(args); return a, out, tr, (args[0], args[1], tuple(args[2]))

def runs():
    from multiprocessing import Pool
    eco, mdb, RE, wall, ledger = load_engine(); A = arms_table(RE); tasks = []
    for a, v in A.items():
        n = nseeds(a, v["cfg"])
        for b in range(BLOCKS):
            ks = [K0 + 1000 * b + i for i in range(n)]
            for i in range(0, n, 2): tasks.append((a, b, ks[i:i + 2]))
    random.Random(1).shuffle(tasks)   # all arms x blocks interleaved and run simultaneously, not arm by arm
    print(f"runs: {len(tasks)} tasks, {len(A)} arms, {BLOCKS} blocks, horizon {HORIZON} months", flush=True)
    acc = {a: [] for a in A}; TR = {}; t0 = time.time(); w = int(os.environ.get("LO_WORKERS", 7))
    CK = os.path.join(OUT, "runs_checkpoint.pkl"); done = set()
    if os.path.exists(CK):   # resume: skip tasks already finished
        ck = pickle.load(open(CK, "rb")); acc, TR, done = ck["acc"], ck["TR"], ck["done"]; print(f"resuming from checkpoint: {len(done)} tasks done", flush=True)
    todo = [t for t in tasks if (t[0], t[1], tuple(t[2])) not in done]
    def save():
        pickle.dump(dict(acc=acc, TR=TR, done=done), open(CK + ".tmp", "wb")); os.replace(CK + ".tmp", CK)
    def task_key(a, out): return None
    with Pool(w, initializer=_init) as pool:
        for i, (a, out, tr, key) in enumerate(pool.imap_unordered(task_k, todo), 1):
            acc[a] += out; TR[a] = tr if a not in TR else TR[a] + tr; done.add(key)
            if i % 50 == 0 or i == len(todo): print(f"  {len(done)}/{len(tasks)} tasks t={time.time()-t0:.0f}s", flush=True); save()
    pickle.dump(dict(acc=acc, TR=TR, horizon=HORIZON, blocks=BLOCKS, runtime_s=time.time() - t0), open(os.path.join(OUT, "runs.pkl"), "wb"))
    print("runs DONE", sum(len(v) for v in acc.values()), "tanks", f"{time.time()-t0:.0f}s")

# ------------------------------------------------------------------ convergence / settled state (summaries of engine outputs only)
def converge():
    import pandas as pd
    D = pickle.load(open(os.path.join(OUT, "runs.pkl"), "rb")); acc, TR = D["acc"], D["TR"]
    CIRC, DORM, OVERT, CLEARED, LOST, SPONGE = range(6); months = np.arange(6, D["horizon"] + 1, 6)
    def at(m): return int(np.where(months == m)[0][0])
    marks = [m for m in (60, 120, 240, 360, 480) if m in months]; out = {}
    for a, L in acc.items():
        if not L: continue
        T = np.stack([x["traj"] for x in L])                                  # tanks x 80 x 6 (engine census every 6 months)
        ov = T[:, :, OVERT] > 0; rs = (T[:, :, DORM] + T[:, :, SPONGE]) > 0; el = ~ov & ~rs
        blk = np.array([x["block"] for x in L]); o = dict(n_tanks=len(L), tanks_per_block=int(len(L) / max(1, len(set(blk)))))
        for nm, X in (("overt_any", ov), ("reservoir", rs), ("eliminated", el)):
            curve = X.mean(0); d = {f"m{m}": float(curve[at(m)]) for m in marks}
            diff = X[:, at(marks[-1])].astype(float) - X[:, at(marks[-2])].astype(float)
            d["delta_last_window"] = float(diff.mean()); d["delta_last_window_ci95"] = [float(diff.mean() - 1.96 * diff.std(ddof=1) / math.sqrt(len(diff))), float(diff.mean() + 1.96 * diff.std(ddof=1) / math.sqrt(len(diff)))]
            d["per_decade_last"] = float((curve[-1] - curve[at(marks[-2])]) / ((marks[-1] - marks[-2]) / 120))
            bv = [float(X[blk == b, -1].mean()) for b in sorted(set(blk))]; d["final_by_block"] = bv; d["final_block_sd"] = float(np.std(bv, ddof=1)) if len(bv) > 1 else None
            d["curve"] = [float(v) for v in curve]
            d["settled"] = bool(abs(d["delta_last_window"]) <= 0.01 and max(abs(v) for v in d["delta_last_window_ci95"]) <= 0.02)
            o[nm] = d
        o["mean_cells_final"] = {s: float(T[:, -1, i].mean()) for i, s in enumerate(["circ", "dorm", "overt", "cleared", "lost", "sponge"])}
        o["mean_overt_cells_curve"] = [float(v) for v in T[:, :, OVERT].mean(0)]
        o["recon_fail_total"] = int(sum(x["recon_fail"] for x in L)); o["recon_checks_total"] = int(sum(x["recon_checks"] for x in L))
        o["shade_recon_bad_total"] = int(sum(x["shade_bad"] for x in L))
        # final organ shares of overt colonies (engine's col_count per lineage organ list)
        # shading Markov fixed point from the engine's own month-to-month band transition counts (summed over organs)
        tr = TR[a].sum(0).astype(float); P4 = tr[:4] / np.maximum(tr[:4].sum(1, keepdims=True), 1); v = tr[4] / max(tr[4].sum(), 1)
        absorbing = [eco_band for eco_band, i in zip(["dark", "quiet", "active", "overt"], range(4)) if P4[i, i] >= 0.9999]
        vv = v.copy()
        for _ in range(20000): vv = vv @ P4
        o["shade"] = dict(P_month=P4.round(4).tolist(), new_cell_entry=v.round(4).tolist(), absorbing_bands=absorbing, limit_from_new_cell=dict(zip(["dark", "quiet", "active", "overt"], vv.round(4).tolist())),
                          limit_steps=20000)
        out[a] = o
    # bottleneck: same recipe as analyze_eco2.py (McFadden pseudo-R2 of P(overt)), final horizon
    from sklearn.linear_model import LogisticRegression
    BN = {}
    for a in ("C_OFF", "C_ON", "CC_OFF", "CC_ON", "Wmax_OFF", "ALL_OFF", "ALL_ON"):
        L = [x for x in acc.get(a, []) if x["tank"] != "MIXED"]
        if len(L) < 50: continue
        y = np.array([int(x["rows"][0]["overt"] > 0) for x in L])
        if y.min() == y.max(): BN[a] = dict(note="no variation in outcome"); continue
        def mcf(X):
            lr = LogisticRegression(max_iter=3000, C=1e4).fit(X, y); p = np.clip(lr.predict_proba(X)[:, 1], 1e-9, 1 - 1e-9)
            ll = np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)); p0 = y.mean(); ll0 = len(y) * (p0 * math.log(p0) + (1 - p0) * math.log(1 - p0)); return float(1 - ll / ll0)
        typ = pd.get_dummies([x["tank"] for x in L]).values.astype(float)
        pc = list(L[0]["params"]); Pm = np.column_stack([np.log(np.array([x["params"][c] for x in L], float)) if c not in ("vt", "col_accept") else np.array([x["params"][c] for x in L], float) for c in pc])
        sd = Pm.std(0); sd[sd == 0] = 1; Pm = (Pm - Pm.mean(0)) / sd
        Sk = np.array([[x["shocks"][q] for q in sorted(x["shocks"])] for x in L], float)
        shed = np.log1p(np.array([x["rows"][0]["shed"] for x in L], float))[:, None]
        r_t = mcf(typ); r_p = mcf(np.hstack([typ, Pm])); r_s = mcf(np.hstack([typ, Pm, Sk])); r_all = mcf(np.hstack([typ, Pm, Sk, shed])); r_shed_only = mcf(np.hstack([typ, shed]))
        sh = np.array([x["rows"][0]["shed"] for x in L]); z = sh == 0
        BN[a] = dict(n=len(y), type_only=r_t, plus_params=r_p, plus_shocks=r_s, plus_realized_cells=r_all, type_plus_cells_only=r_shed_only,
                     frac_tanks_zero_cells=float(z.mean()), p_overt_if_zero_cells=float(y[z].mean()) if z.any() else None, p_overt_if_cells=float(y[~z].mean()) if (~z).any() else None)
    J(dict(horizon=D["horizon"], blocks=D["blocks"], months=months.tolist(), arms=out, bottleneck=BN, runtime_s=D["runtime_s"]), "converged.json")
    print("CONVERGE written", len(out), "arms")

if __name__ == "__main__":
    {"preflight": preflight, "manifest": manifest, "runs": runs, "converge": converge}[sys.argv[1]]()
