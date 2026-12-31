#!/usr/bin/env python3
"""Play a copied save on, AI only, until a clock time; always ends with `stop`. Run in WSL from the repo checkout.

late_run.py --save te_qa_copy_x --as TNG --hours 3.5 --out DIR --permission "..." [--days 100] [--max-days N] [--setup-args ...]
Everything after `--` goes to `start` as it stands (--add-mod, --unresponsive-s ...).
"""
import argparse, json, subprocess, sys, time
from pathlib import Path

ap = argparse.ArgumentParser()
for a in ("--save", "--as", "--out", "--permission"):
    ap.add_argument(a, required=True, dest=a.strip("-") + "_")
ap.add_argument("--hours", type=float, required=True)
ap.add_argument("--days", type=int, default=100)
ap.add_argument("--max-days", type=int, default=10**6)
ap.add_argument("--probe", action="store_true")
ap.add_argument("rest", nargs="*")
o = ap.parse_args()
out = Path(o.out_); out.mkdir(parents=True, exist_ok=True)
log = (out / "driver.log").open("a")


def verb(*args, limit=3600):
    t = time.time()
    r = subprocess.run([sys.executable, "-m", "game_qa", *args], capture_output=True, text=True, timeout=limit)
    try:
        d = json.loads(r.stdout)
    except ValueError:
        d = {"raw": r.stdout[-2000:], "err": r.stderr[-2000:]}
    line = "%s %s rc=%d %.0fs %s" % (time.strftime("%H:%M:%S"), " ".join(args)[:120], r.returncode, time.time() - t,
                                     json.dumps(d)[:1500])
    print(line, file=log, flush=True); print(line[:400], flush=True)
    return r.returncode, d


end, passed, bad = time.time() + o.hours * 3600, 0, 0
try:
    rc, d = verb("start", "--permission", o.permission_, "--as", o.as_, "--save", o.save_, *o.rest)
    if rc:
        sys.exit("start refused: %s" % json.dumps(d)[:800])
    rc, d = verb("enter-game")
    if rc:
        sys.exit("enter-game failed")
    if o.probe:
        verb("console", "event te_debug_ai_probe.1")
    while time.time() < end and passed < o.max_days:
        t = time.time()
        rc, d = verb("advance", str(min(o.days, o.max_days - passed)))
        text = json.dumps(d)
        if rc == 0:
            passed, bad = passed + o.days, 0
            print("%.2f s a game day, pauses included" % ((time.time() - t) / o.days), file=log, flush=True)
        elif '"stalled"' in text and "days passed in" in text:      # only out of rounds: time did pass
            bad += 1
            if bad > 20:
                break
        else:                                                       # crash, left_running, a frozen window
            break
    verb("selfchecks")
finally:
    verb("stop")
    verb("doctor")
