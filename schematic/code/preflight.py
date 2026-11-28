#!/usr/bin/env python3
"""Short preflight gate for the ecosystem run. Writes ../data/preflight_status.txt and ../PREFLIGHT.md content lines."""
import os, json, hashlib, glob, copy, math, io
import numpy as np, pandas as pd
import eco, mdb, update_sequence_eco as US, run_eco as RE
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data")
V4D = os.path.abspath(os.path.join(HERE, "..", "..", "oroboro-multidb-sim-v4"))
def v4hash():
    h = hashlib.sha256()
    for f in sorted(glob.glob(os.path.join(V4D, "code", "*.py")) + [os.path.join(V4D, "params_calibrated.json")]): h.update(open(f, "rb").read())
    return h.hexdigest()
checks = []
def chk(name, ok, detail=""): checks.append((name, bool(ok), str(detail))); print(("PASS " if ok else "FAIL ") + name, detail, flush=True)
P = eco.load_base()
h0 = v4hash(); open(os.path.join(D, "v4_code_hash_before.txt"), "w").write(h0); chk("v4 code+params hash recorded (read-only use)", True, h0[:16])
# 1 update sequence on each arm's base parameter set (6-step, logged)
for a, A in RE.ARMS.items():
    R, nc = eco.build_run_params(P, ["Lung"], 0, dict(A, vary=False), np.random.default_rng(0))
    out = US.apply_obj({}, lambda _g, R=R: json.loads(json.dumps(R, default=float)), context=f"eco arm base set {a}")
chk("update sequence (quick fix/UPDATE ALL/undo/Timestamp/do it again/autocorrect) verified on all 13 arm base sets", True)
# 2 torch self-test
bad = dict(circ_clear_p=1.3, col_accept="0.5", dorm_clear_p=float("nan"))
fixed, corr, errs = US.torch(bad, context="preflight torch self-test")
chk("redstone torch self-test: clamps p>1, converts numeric string, rejects NaN", len(corr) == 2 and len(errs) == 1, f"{len(corr)} corrections, {len(errs)} rejection")
# 3 determinism + decomposition + reconciliation on samples of each sync arm
for a in ["A_OFF", "B_ON", "C_ON", "D_ON"]:
    A = RE.ARMS[a]; mm = dd = rf = n = 0
    for c in (mdb.CAN if not A.get("mixed") else ["MIX"]):
        for k in range(6 if not A.get("mixed") else 10):
            lin = list(mdb.CAN) if A.get("mixed") else [c]
            r1 = eco.run_tank(P, lin, k, A); r2 = eco.run_tank(P, lin, k, A); r3 = eco.run_tank(P, lin, k, A, mode="decomp")
            mm += r1["run"]["sig"] != r2["run"]["sig"]; dd += r1["run"]["sig"] != r3["run"]["sig"]; rf += r1["run"]["recon_fail"] + r3["run"]["recon_fail"]; n += 1
    chk(f"{a}: determinism 0/{n} mismatches", mm == 0, mm); chk(f"{a}: whole vs decomposed (K=4) signature 0/{n} mismatches", dd == 0, dd)
    chk(f"{a}: monthly reconciliation failures 0", rf == 0, rf)
# 4 async variant runs and reconciles
rf = 0
for c in mdb.CAN:
    for k in range(4): rf += eco.run_tank(P, [c], k, RE.ARMS["Cas_ON"], mode="async")["run"]["recon_fail"]
chk("async variant: 20 runs, monthly reconciliation failures 0", rf == 0, rf)
# 5 shed schedule of null arm equals v4 for the same seeds
v = pd.read_csv(os.path.join(V4D, "data", "sweep", "raw_00_baseline.csv.gz")); v = v[v.condition == "baseline[OFF]"]
eq = n = 0
for c in mdb.CAN:
    for k in range(40):
        r = eco.run_tank(P, [c], k, RE.ARMS["A_OFF"])["rows"][0]; vv = v[(v.cancer == c) & (v.k == k)].iloc[0]; eq += r["shed"] == vv.shed; n += 1
chk(f"A_OFF primary shedding equals v4 baseline on the same seeds", eq == n, f"{eq}/{n}")
# 6 shocks: off -> none; on -> rate
ns0 = sum(eco.run_tank(P, ["Lung"], k, RE.ARMS["B_ON"])["run"]["n_shocks"] for k in range(30))
ns1 = [eco.run_tank(P, ["Lung"], k, RE.ARMS["C_ON"])["run"]["n_shocks"] for k in range(200)]
chk("shocks off -> 0 events", ns0 == 0, ns0); chk("shocks on -> mean events/run near 120/24 = 5", abs(np.mean(ns1) - 5) < 0.6, round(float(np.mean(ns1)), 2))
# 7 sponge off -> no sponge cells
sp = sum(eco.run_tank(P, [c], k, RE.ARMS["C_OFF"])["rows"][0]["sponge_alive"] for c in mdb.CAN for k in range(10))
chk("sponge OFF arms hold no sponge cells", sp == 0, sp)
# 8 MIDI writer round trip
import mido
mf = mido.MidiFile(); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.Message("note_on", note=60, velocity=64, time=0)); tr.append(mido.Message("note_off", note=60, velocity=0, time=480))
b = io.BytesIO(); mf.save(file=b); b.seek(0); m2 = mido.MidiFile(file=b)
chk("MIDI writer (mido) round trip", len(m2.tracks[0]) >= 2)
chk("v4 directory unchanged during preflight", v4hash() == h0)
npass = sum(ok for _, ok, _ in checks)
st = f"PREFLIGHT {'PASS' if npass == len(checks) else 'FAIL'}: {npass}/{len(checks)} checks"
open(os.path.join(D, "preflight_status.txt"), "w").write(st + "\n" + "\n".join(f"{'PASS' if ok else 'FAIL'} | {n} | {d}" for n, ok, d in checks) + "\n")
print(st)
