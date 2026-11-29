#!/usr/bin/env python3
"""oro job: launcher-only rerun of the Oroboro metastasis engine. Run with:
    /workspace/oroboro-launcher/oro python /workspace/launcher-only-rerun/job
(`oro python` finds this main.py, cds here and runs python3 main.py.) Stages (ORO_STAGES, comma list; default all):
preflight, manifest, runs, converge, inquire, respond. Each stage is a python3 child; output teed to ../logs/<stage>.log with MT stamps.
Speculative modeling only; no clinical claims."""
import os, sys, subprocess, time, json, datetime
from zoneinfo import ZoneInfo
JOB = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(JOB); LOGS = os.path.join(ROOT, "logs"); os.makedirs(LOGS, exist_ok=True)
MT = ZoneInfo("America/Denver")
def now(): return datetime.datetime.now(MT).strftime("%Y-%m-%d %H:%M:%S %Z")
MAN = os.path.join(LOGS, "job_manifest.json"); man = json.load(open(MAN)) if os.path.exists(MAN) else dict(invocations=[])
def ancestry(n=4):
    out = []; pid = os.getppid()
    for _ in range(n):
        try:
            out.append(open(f"/proc/{pid}/cmdline", "rb").read().replace(b"\0", b" ").decode().strip()[:200])
            pid = int(open(f"/proc/{pid}/stat").read().split(")")[1].split()[1])
        except Exception: break
    return out
STAGES = [s for s in os.environ.get("ORO_STAGES", "preflight,manifest,runs,converge,inquire,respond").split(",") if s]
inv = dict(start_mt=now(), stages=STAGES, parents=ancestry(), python=sys.version.split()[0], results=[]); man["invocations"].append(inv)
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
for st in STAGES:
    cmd = ["python3", "-u", os.path.join(ROOT, "respond", st + ".py")] if st in ("respond", "inquire") else ["python3", "-u", os.path.join(JOB, "lorun.py"), st]
    lf = os.path.join(LOGS, f"{st}.log"); t0 = time.time(); print(f"[oro-job launcher-only {now()}] stage {st}", flush=True)
    with open(lf, "a") as f:
        f.write(f"\n===== {now()} {' '.join(cmd)}\n"); f.flush()
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
        for line in p.stdout:
            f.write(line); f.flush(); print("    " + line.rstrip(), flush=True)
        rc = p.wait()
    inv["results"].append(dict(stage=st, rc=rc, seconds=round(time.time() - t0), end_mt=now())); json.dump(man, open(MAN, "w"), indent=1)
    if rc != 0: print(f"stage {st} FAILED rc={rc}", flush=True); sys.exit(rc)
print(f"[oro-job launcher-only {now()}] all stages ok", flush=True)
