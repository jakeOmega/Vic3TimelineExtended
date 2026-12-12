#!/usr/bin/env python3
"""Measure how many scripted effects the game loads: a throwaway mod of dummy effects, one harness session a total.

    python3 scripts/analysis/effect_ceiling_probe.py 8195 70000          # the plan: each total's dummies and commands
    python3 scripts/analysis/effect_ceiling_probe.py --write 8195        # the throwaway mod and its setup, one total
    python3 scripts/analysis/effect_ceiling_probe.py 8195 70000 --permission "<the owner's words, and when>" \\
            --out DIR [--flag <wave folder>/GAME_RUNNING]                # run the sessions itself, one a total

It measures the QA harness's launches only. A player's game never finishes loading once vanilla and its mods define
more than about 8,189 scripted effects, on 1.15.2 and 1.15.3 alike, and the harness's launches on 1.15.3 past that
line sometimes load and sometimes hang (#2554): 70,000 loaded here, and the mod at 8,290 on 2026-12-11 while the
owner's own launches of the same build hung, but a harness run hung at 8,199 on 2026-12-12
(docs/guides/scripting_best_practices.md, "The Game Hangs on Load Once Vanilla and Its Mods Define About 8,190
Scripted Effects (1.15.2 and 1.15.3)"). So a total that loads here
says nothing about a player's game; the patch runbook's § 6b checks the line by the owner's launch. This tool still
finds where a harness launch stops, which bounds `game_qa`'s `effect_ceiling`. The 2026-12-01 re-measure (#2237) ran its method at five totals, 7,200,
8,195, 16,390, 40,000 and 70,000, from two scratch scripts that this tool makes one (that night's sessions also ran a
scope probe of the Private Actors effects, two setups more, so their base was two higher than this tool's).

A TOTAL is every scripted effect the game loads, counted as the harness counts it (`game_qa.effects.count`, the
budget script's counter): vanilla's figure (`scripted_effect_budget.VANILLA_EFFECTS`), the deployed mod, the
throwaway mod's dummies, and the harness's overlay with this probe's one setup. The base is all of that but the
dummies, so a total gets TOTAL less the base dummies.

The throwaway mod (default `D:\\vic3_qa_variants\\te_hang_probe`, beside the harness's other variants; `--folder`
gives another, as a drive path or its /mnt path) holds:
  - `common/scripted_effects/te_hang_probe.txt`: `te_hang_probe_NNNNN = { set_global_variable = { name =
    te_hang_probe_ran value = NNNNN+1 } }`, each dummy with a body of its own, so a call shows which body ran;
  - `common/script_values/te_hang_probe_values.txt`: `te_hang_probe_marker = 42`, which the harness's `read` reads;
  - `.metadata/metadata.json`, which `--add-mod` asks for;
  - `te_hang_probe_setup.txt` at its root, where the game reads nothing: the setup, which calls a spread of dummies
    by name (`spread`: the first and the last, the quarters, and three either side of the 1.15.2 line and of each
    power of two from 2^14 up, as placed in the whole count) and logs `TE_HP total=T dummy=I want=I+1 ran=<what ran>`
    for each, then the marker.
A later `--write` rewrites all four for its own total.

What a session shows: `run-setup hp` answers the TE_HP lines, and every one reads `want=N ran=N` (`judge` reads
them); `read te_hang_probe_marker` answers 42. A total past a line would not load: the load stops right after the
log's game-rules line (`Duplicated key free_construction ... 00_game_rules.txt`), CPU busy and nothing logged, and
the harness's load watch ends the game itself, so `start` answers `refused: load_hung` with the restore done. Then
the line lies between the last total that loaded and this one.

The rules, which `--permission` does not lift: ask the owner before any launch (the game-qa skill's rule 1) and pass
their words; create the wave's GAME_RUNNING flag before the first start and remove it after the last stop
(docs/guides/git_workflow.md; `--flag` does both); and run no tests, preflight or audit beside the game. `start` runs
with VIC3_QA_EFFECT_CEILING=off, so that the harness's own refusal (past `MEASURED_LOADS`) does not stop a total
meant to go past it. Without `--permission` nothing is launched.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections.abc import Callable, Iterable
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
from game_qa import effects  # noqa: E402

DEFAULT_FOLDER = "D:\\vic3_qa_variants\\te_hang_probe"
PREFIX = "te_hang_probe_"
EFFECTS_FILE = Path("common") / "scripted_effects" / "te_hang_probe.txt"
VALUES_FILE = Path("common") / "script_values" / "te_hang_probe_values.txt"
SETUP_FILE = "te_hang_probe_setup.txt"
SETUP_NAME = "hp"
SETUPS = 1                      # the setup above: the overlay adds one effect for it
MARKER = "te_hang_probe_marker"
MARKER_VALUE = 42
MIN_DUMMIES = 6
EITHER_SIDE = 3                 # how far either side of a line the spread's pair sits
FIRST_POWER = 14                # 2^13 is the 1.15.2 line's neighbour (8,192), which the line itself stands for
CEILING_OFF = {"VIC3_QA_EFFECT_CEILING": "off"}
TIMEOUTS = {"start": 1500, "enter-game": 600, "run-setup": 400, "read": 300, "stop": 900, "doctor": 120}
_TE_HP = re.compile(r"TE_HP total=(\d+) dummy=(\d+) want=(\d+) ran=(\S+)")
_TE_HP_MARKER = re.compile(r"TE_HP total=(\d+) marker=(\S+) want=(\d+)")


class ProbeError(Exception):
    """A total the probe cannot write."""


def wsl_path(folder: str) -> Path:
    """A `D:\\x\\y` path as `/mnt/d/x/y`; any other path as it is."""
    m = re.match(r"^([A-Za-z]):[\\/](.*)$", folder)
    if m:
        return Path("/mnt") / m.group(1).lower() / m.group(2).replace("\\", "/")
    return Path(folder)


def windows_path(folder: str) -> str:
    """The spelling `--add-mod` takes: a `/mnt/d/x/y` path as `D:\\x\\y`; any other as it is."""
    m = re.match(r"^/mnt/([a-z])(?:/(.*))?$", folder)
    if m:
        return "%s:\\%s" % (m.group(1).upper(), (m.group(2) or "").replace("/", "\\"))
    return folder


def base(deployed: Path) -> int:
    """What a session loads besides the dummies: vanilla's figure and the deployed mod (as `effects.count` counts
    them), the overlay's own effects and this probe's setup."""
    counted = effects.count([("deployed", Path(deployed))])
    if counted["not_counted"]:
        raise ProbeError("the deployed mod could not be counted: %s" % counted["not_counted"])
    return counted["total"] + effects.budget().HARNESS_SLOTS_AND_FIXED + SETUPS


def dummies(total: int, base_count: int) -> int:
    """How many dummies bring a session of `base_count` to `total`; ProbeError when too few."""
    n = total - base_count
    if n < MIN_DUMMIES:
        raise ProbeError("a total of %d leaves %d dummies over a base of %d: ask for at least %d"
                         % (total, n, base_count, base_count + MIN_DUMMIES))
    return n


def spread(total: int, base_count: int) -> list[int]:
    """The dummies the setup calls, by index: the first and the last, the quarters, and EITHER_SIDE either side of
    the 1.15.2 line and of each power of two from 2^FIRST_POWER up to `total`, placing dummy i at `base_count + i`
    in the whole count."""
    n = total - base_count
    picks = {0, n // 4, n // 2, (3 * n) // 4, n - 1}
    lines = [effects.budget().HUNG_ON_1_15_2]
    power = 2 ** FIRST_POWER
    while power <= total:
        lines.append(power)
        power *= 2
    for line in lines:
        for off in (-EITHER_SIDE, EITHER_SIDE):
            i = line - base_count + off
            if 0 <= i < n:
                picks.add(i)
    return sorted(picks)


def name(i: int) -> str:
    return "%s%05d" % (PREFIX, i)


def setup_text(total: int, n: int, picks: Iterable[int]) -> str:
    """The setup's body: each picked dummy called by name, with a line saying which body ran; then the marker."""
    picks = list(picks)
    lines = ["# Effect-count probe, total %d: %d dummies. Calls %d of them by name; each must record its own number "
             "plus one." % (total, n, len(picks)),
             "# Then the marker value the throwaway mod defines (%d)." % MARKER_VALUE]
    clear = "if = { limit = { has_global_variable = te_hang_probe_ran } remove_global_variable = te_hang_probe_ran }"
    for i in picks:
        lines += [
            clear,
            "%s = yes" % name(i),
            "if = {",
            "\tlimit = { has_global_variable = te_hang_probe_ran }",
            "\tdebug_log = \"TE_HP total=%d dummy=%d want=%d ran=[GetGlobalVariable('te_hang_probe_ran').GetValue|0]\""
            % (total, i, i + 1),
            "}",
            "else = { debug_log = \"TE_HP total=%d dummy=%d want=%d ran=NOTHING\" }" % (total, i, i + 1),
        ]
    lines += [
        "set_global_variable = { name = te_hang_probe_m value = %s }" % MARKER,
        "debug_log = \"TE_HP total=%d marker=[GetGlobalVariable('te_hang_probe_m').GetValue|0] want=%d\""
        % (total, MARKER_VALUE),
        "remove_global_variable = te_hang_probe_m",
        clear,
    ]
    return "\n".join(lines) + "\n"


def write(folder: Path, total: int, base_count: int, game_version: str = "") -> dict:
    """Write the throwaway mod and its setup for `total` into `folder` (made if missing; our files there are
    rewritten). Returns what was written: the total, the base, the dummies, the ones called and the setup's path."""
    n = dummies(total, base_count)
    picks = spread(total, base_count)
    folder = Path(folder)
    files = {
        folder / ".metadata" / "metadata.json": json.dumps({
            "name": "te hang probe", "id": "", "version": "1", "supported_game_version": game_version,
            "short_description": "Throwaway: dummy scripted effects for an effect-count probe "
                                 "(scripts/analysis/effect_ceiling_probe.py).",
            "tags": [], "relationships": [], "game_custom_data": {"multiplayer_synchronized": True}}, indent="\t")
        + "\n",
        folder / EFFECTS_FILE: "\ufeff" + "".join(
            "%s = { set_global_variable = { name = te_hang_probe_ran value = %d } }\n" % (name(i), i + 1)
            for i in range(n)),
        folder / VALUES_FILE: "\ufeff%s = %d\n" % (MARKER, MARKER_VALUE),
        folder / SETUP_FILE: setup_text(total, n, picks),
    }
    for path, text in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return {"total": total, "base": base_count, "dummies": n, "called": picks, "setup": str(folder / SETUP_FILE)}


def judge(lines: Iterable[str], picks: Iterable[int]) -> dict:
    """Read the setup's TE_HP lines: `ok` when every picked dummy ran its own body and the marker read its value.
    `wrong` lists the dummies whose line read another number or NOTHING; `missing` those with no line."""
    seen, wrong, marker = set(), [], None
    for line in lines:
        m = _TE_HP.search(line)
        if m:
            i, want, ran = int(m.group(2)), m.group(3), m.group(4)
            seen.add(i)
            if ran != want:
                wrong.append({"dummy": i, "want": int(want), "ran": ran})
            continue
        m = _TE_HP_MARKER.search(line)
        if m:
            marker = m.group(2)
    missing = sorted(set(picks) - seen)
    ok = not wrong and not missing and marker == str(MARKER_VALUE)
    return {"ok": ok, "ran": len(seen) - len(wrong), "wrong": wrong, "missing": missing, "marker": marker}


def commands(total: int, folder: str, country: str, permission: str | None = None) -> list[str]:
    """One session's commands, as a shell runs them."""
    setup = wsl_path(folder) / SETUP_FILE
    return [
        "python3 scripts/analysis/effect_ceiling_probe.py --write %d --folder '%s'" % (total, folder),
        "VIC3_QA_EFFECT_CEILING=off python3 -m game_qa start --permission \"%s\" --as %s --add-mod '%s' --setup %s=%s"
        % (permission or "<the owner's words, and when>", country, windows_path(folder), SETUP_NAME, setup),
        "python3 -m game_qa enter-game",
        "python3 -m game_qa run-setup %s         # every TE_HP line reads want=N ran=N" % SETUP_NAME,
        "python3 -m game_qa read %s   # %d" % (MARKER, MARKER_VALUE),
        "python3 -m game_qa stop",
        "python3 -m game_qa doctor",
    ]


def plan(totals: Iterable[int], base_count: int, deployed: Path, folder: str, country: str) -> str:
    """What each total loads and the commands of its session."""
    b = effects.budget()
    mod = base_count - b.VANILLA_EFFECTS - b.HARNESS_SLOTS_AND_FIXED - SETUPS
    out = ["Base %s: vanilla %s (the budget's figure for %s), the deployed mod %s (%s), the harness's overlay %d "
           "and this probe's setup %d." % (format(base_count, ","), format(b.VANILLA_EFFECTS, ","), b.VANILLA_VERSION,
                                           format(mod, ","), deployed, b.HARNESS_SLOTS_AND_FIXED, SETUPS),
           "Rules: the owner's go-ahead before any launch, passed as --permission; the wave's GAME_RUNNING flag "
           "from the first start to the last stop; no tests, preflight or audit beside the game.", ""]
    for total in totals:
        n = dummies(total, base_count)
        out.append("Total %s: %s dummies; the setup calls %s." % (
            format(total, ","), format(n, ","), ", ".join(str(i) for i in spread(total, base_count))))
        out += ["  " + line for line in commands(total, folder, country)]
        out.append("")
    out.append("A total that hangs: `start` answers `refused: load_hung` (the load stopped after the game-rules line "
               "and logged nothing for 120 s); the harness has ended the game and restored. The line lies between "
               "the last total that loaded and that one.")
    return "\n".join(out)


def _verb(argv: list[str], timeout: int, out: Path, label: str, run: Callable, env: dict | None = None) -> dict:
    """Run one harness verb, keep its reply in `out/label.json`, and return {exit, reply}."""
    try:
        done = run([sys.executable, "-m", "game_qa", *argv], cwd=REPO_ROOT, capture_output=True, text=True,
                   timeout=timeout, env=dict(os.environ, **(env or {})))
        code, text = done.returncode, done.stdout or ""
    except subprocess.TimeoutExpired:
        code, text = None, ""
    (out / ("%s.json" % label)).write_text(text or json.dumps({"timeout_s": timeout}), encoding="utf-8")
    try:
        reply = json.loads(text) if text.strip() else {}
    except ValueError:
        reply = {"unparsed": text[-2000:]}
    return {"exit": code, "reply": reply}


def run_sessions(totals: Iterable[int], permission: str, out: Path, *, folder: str, deployed: Path, country: str,
                 flag: Path | None = None, run: Callable = subprocess.run, log: Callable = print) -> list[dict]:
    """One session a total, in order: write the throwaway mod, start with the harness's refusal off, enter the game,
    run the setup, read the marker, stop and ask `doctor`. Stops after a total that hangs (`load_hung`: the line is
    found) and after a `doctor` that is not clean. Returns one result a total; each verb's reply is kept in `out`."""
    out.mkdir(parents=True, exist_ok=True)
    if flag is not None:
        flag.touch()
    results = []
    try:
        base_count = base(deployed)
        for total in totals:
            written = write(wsl_path(folder), total, base_count)
            result = {"total": total, "dummies": written["dummies"], "called": written["called"]}
            start = _verb(["start", "--permission", permission, "--as", country, "--add-mod", windows_path(folder),
                           "--setup", "%s=%s" % (SETUP_NAME, written["setup"])], TIMEOUTS["start"], out,
                          "start_%d" % total, run, env=CEILING_OFF)
            refused = start["reply"].get("refused") or "exit %s" % start["exit"]
            result["start"] = "ok" if start["exit"] == 0 else refused
            result["effects"] = start["reply"].get("effects")
            if start["exit"] == 0:
                _verb(["enter-game"], TIMEOUTS["enter-game"], out, "enter_%d" % total, run)
                ran = _verb(["run-setup", SETUP_NAME], TIMEOUTS["run-setup"], out, "%s_%d" % (SETUP_NAME, total), run)
                result["dummies_ran"] = judge(ran["reply"].get("lines") or [], written["called"])
                read = _verb(["read", MARKER], TIMEOUTS["read"], out, "read_%d" % total, run)
                reads = read["reply"].get("reads") or [{}]
                result["marker_read"] = reads[0].get("value")
            stop = _verb(["stop"], TIMEOUTS["stop"], out, "stop_%d" % total, run)
            result["stop"] = stop["reply"].get("outcome") or stop["reply"].get("refused")
            doctor = _verb(["doctor"], TIMEOUTS["doctor"], out, "doctor_%d" % total, run)
            result["doctor_ok"] = bool(doctor["reply"].get("ok"))
            results.append(result)
            log(json.dumps(result))
            if result["start"] == "load_hung":
                log("total %d hung while loading: the line lies between the last total that loaded and this one"
                    % total)
                break
            if not result["doctor_ok"]:
                log("doctor is not clean after total %d: stopping here (out/doctor_%d.json)" % (total, total))
                break
    finally:
        if flag is not None:
            flag.unlink(missing_ok=True)
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("totals", nargs="*", type=int, help="totals of scripted effects to load, one session each")
    parser.add_argument("--write", type=int, metavar="TOTAL", help="write the throwaway mod and setup for one total")
    parser.add_argument("--folder", default=DEFAULT_FOLDER,
                        help="the throwaway mod's folder, a drive path or its /mnt path (default: %(default)s)")
    parser.add_argument("--deployed", type=Path, help="the deployed mod (default: path_constants.mod_deploy_target)")
    parser.add_argument("--as", dest="country", default="GBR", help="the country each session plays (default GBR)")
    parser.add_argument("--permission", help="the owner's go-ahead for the launches: with it the sessions are run")
    parser.add_argument("--out", type=Path, help="with --permission: the folder for each verb's reply")
    parser.add_argument("--flag", type=Path, help="with --permission: a flag file to hold while the sessions run "
                                                  "(the wave's GAME_RUNNING)")
    args = parser.parse_args(argv)
    if args.deployed is None:
        import path_constants
        args.deployed = Path(path_constants.mod_deploy_target)
    try:
        base_count = base(args.deployed)
        if args.write is not None:
            print(json.dumps(write(wsl_path(args.folder), args.write, base_count)))
            return 0
        if not args.totals:
            parser.error("give the totals to plan, or --write TOTAL")
        for total in args.totals:
            dummies(total, base_count)
        if args.permission is None:
            print(plan(args.totals, base_count, args.deployed, args.folder, args.country))
            return 0
        if args.out is None:
            parser.error("--permission runs the sessions: give --out for their replies")
        results = run_sessions(args.totals, args.permission, args.out, folder=args.folder, deployed=args.deployed,
                               country=args.country, flag=args.flag)
    except (ProbeError, effects.EffectsError) as e:
        print("not done: %s" % e, file=sys.stderr)
        return 2
    return 0 if results and all(r["start"] == "ok" and (r.get("dummies_ran") or {}).get("ok") for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
