"""Is Victoria 3 running on this machine, and how many test workers may run beside it?

A test run on every CPU starves the game. On 2026-12-06 the owner played a 2043 game while another session ran
`preflight.py --changed` (32 pytest workers in WSL): for those twelve minutes the game's weekly ticks took 15 to 30 s
against 5 to 6 before and after, and a game day 4.7 s against 2.1
(`docs/audits/late_game_performance_2044.md`, finding 1). WSL's `nice` does not help: Windows sees the whole VM as one
process and gives it every core it asks for.

So `scripts/preflight.py`, `scripts/run_audits.py` and `conftest.py` ask here. While a `victoria3.exe` is running, a test run starts on
`workers_beside_game()` workers, and a run already going on more than that has each worker rest between tests so that
the run as a whole uses about that many CPUs (`rest_after`). `VIC3_GAME_THROTTLE=off` switches both off.

The look is one `tasklist.exe` call, about 0.16 s from WSL. Its answer is shared between a run's workers through a
small file in the temp folder and reused for `CACHE_SECONDS`. Anywhere `tasklist.exe` is not on the PATH (CI, a cloud
container, macOS), no game is running and nothing is ever throttled.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time

ENV_SWITCH = "VIC3_GAME_THROTTLE"
"""Set to `off` (or `0`, `no`, `false`) to run at full speed beside a game."""

CACHE_SECONDS = 20.0
"""How long one look is reused. A game takes minutes to load, so a run notices one within its load."""

CPU_DIVISOR = 8
"""A test run beside the game keeps to one CPU in this many (4 of 32). Measured on 2026-12-06 on a 16-core, 32-thread
machine, a late game's day beside N busy WSL processes: none 1.54 s, 4 1.89 s (+23%), 8 2.16 s (+40%), 16 3.82 s,
32 5.70 s (`docs/audits/late_game_performance_2044.md`, finding 1). Even a few cost the game time, so the allowance is
small."""

MOST_REST_S = 120.0
"""The longest a worker rests after one test, so a single very long test cannot park a worker for many minutes."""

IMAGE = "victoria3.exe"


def switched_off(environ=None) -> bool:
    value = (os.environ if environ is None else environ).get(ENV_SWITCH, "")
    return value.strip().lower() in ("off", "0", "no", "false")


def look(run=subprocess.run, which=shutil.which) -> bool:
    """One look at the machine's processes: is a `victoria3.exe` among them? False where it cannot be told."""
    exe = which("tasklist.exe")
    if not exe:
        return False
    try:
        out = run([exe, "/FI", f"IMAGENAME eq {IMAGE}", "/NH", "/FO", "CSV"],
                  capture_output=True, text=True, timeout=10, check=False)
    except (OSError, subprocess.SubprocessError):
        return False
    return f'"{IMAGE}"' in (out.stdout or "").lower()


def cache_path() -> str:
    uid = os.getuid() if hasattr(os, "getuid") else 0
    return os.path.join(tempfile.gettempdir(), f"vic3te_game_running_{uid}.json")


def _read_cache(path: str, now: float, max_age: float):
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        looked, running = float(data["looked"]), bool(data["running"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    # A look dated after `now` is another clock's (WSL steps its clock): take a fresh one.
    return running if 0 <= now - looked < max_age else None


def _write_cache(path: str, now: float, running: bool) -> None:
    try:
        staged = f"{path}.{os.getpid()}"
        with open(staged, "w", encoding="utf-8") as handle:
            json.dump({"looked": now, "running": running}, handle)
        os.replace(staged, path)
    except OSError:
        pass


def game_running(*, max_age: float = CACHE_SECONDS, clock=time.time, looker=look, path: str | None = None,
                 environ=None) -> bool:
    """Whether Victoria 3 is running, by a look at most `max_age` seconds old. Never raises."""
    if switched_off(environ):
        return False
    path = cache_path() if path is None else path
    now = clock()
    cached = _read_cache(path, now, max_age)
    if cached is not None:
        return cached
    running = bool(looker())
    _write_cache(path, now, running)
    return running


def workers_beside_game(cpus: int | None = None) -> int:
    """How many test workers (or audits at a time) may run while the game does: one CPU in `CPU_DIVISOR`, at least
    2."""
    cpus = cpus or os.cpu_count() or 2
    return max(2, cpus // CPU_DIVISOR)


def rest_after(seconds_worked: float, workers: int, cpus: int | None = None) -> float:
    """How long one of `workers` workers rests after `seconds_worked` of a test, so that all of them together use
    about `workers_beside_game()` CPUs. 0 when the run is already that small."""
    allowed = workers_beside_game(cpus)
    if workers <= allowed or seconds_worked <= 0:
        return 0.0
    return min(MOST_REST_S, seconds_worked * (workers / allowed - 1))
