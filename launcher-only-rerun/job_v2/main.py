#!/usr/bin/env python3
"""oro job v2: run with  /workspace/oroboro-launcher/oro python /workspace/launcher-only-rerun/job_v2
Stages (ORO_STAGES; default inquire_v2,respond_v2): ../respond/<stage>.py as python3 children; logs in ../logs/<stage>.log (MT).
Speculative modeling only; no clinical claims."""
import os, sys, subprocess, time, json, datetime
from zoneinfo import ZoneInfo
JOB = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(JOB); LOGS = os.path.join(ROOT, "logs"); os.makedirs(LOGS, exist_ok=True)
MT = ZoneInfo("America/Denver"); now = lambda: datetime.datetime.now(MT).strftime("%Y-%m-%d %H:%M:%S %Z")
MAN = os.path.join(LOGS, "job_v2_manifest.json"); man = json.load(open(MAN)) if os.path.exists(MAN) else dict(invocations=[])
pp = os.getppid(); parent = open(f"/proc/{pp}/cmdline", "rb").read().replace(b"\0", b" ").decode()[:200] if os.path.exists(f"/proc/{pp}/cmdline") else ""
STAGES = [s for s in os.environ.get("ORO_STAGES", "inquire_v2,respond_v2").split(",") if s]
inv = dict(start_mt=now(), stages=STAGES, parent=parent, results=[]); man["invocations"].append(inv)
for st in STAGES:
    cmd = ["python3", "-u", os.path.join(ROOT, "respond", st + ".py")]; lf = os.path.join(LOGS, f"{st}.log"); t0 = time.time()
    print(f"[oro-job v2 {now()}] stage {st}", flush=True)
    with open(lf, "a") as f:
        f.write(f"\n===== {now()} {' '.join(cmd)}\n"); f.flush()
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        for line in p.stdout: f.write(line); f.flush(); print("    " + line.rstrip(), flush=True)
        rc = p.wait()
    inv["results"].append(dict(stage=st, rc=rc, seconds=round(time.time() - t0), end_mt=now())); json.dump(man, open(MAN, "w"), indent=1)
    if rc: print(f"stage {st} FAILED rc={rc}", flush=True); sys.exit(rc)
print(f"[oro-job v2 {now()}] all stages ok", flush=True)
