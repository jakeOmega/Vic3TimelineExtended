"""`scripts/analysis/effect_ceiling_probe.py`: the throwaway mod and the session plan that measure how many scripted
effects the game loads (#2237). Nothing here launches a game: the runner is driven by a fake `run`."""

from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts" / "analysis"))
import effect_ceiling_probe as probe  # noqa: E402

from game_qa import effects, overlay  # noqa: E402

# #2237's last comment: the five totals of 2026-12-01, each over a base of 7,149 (vanilla 1,383, the mod 5,731, the
# overlay 32 and that night's three setups), and the dummies each session called.
BASE_2026_12_01 = 7149
CALLED_2026_12_01 = {
    7200: [0, 12, 25, 38, 50],
    8195: [0, 261, 523, 784, 1038, 1044, 1045],
    16390: [0, 1038, 1044, 2310, 4620, 6930, 9232, 9238, 9240],
    40000: [0, 1038, 1044, 8212, 9232, 9238, 16425, 24638, 32850],
    70000: [0, 1038, 1044, 9232, 9238, 15712, 31425, 47138, 58384, 58390, 62850],
}
# 2^15, which that night's scratch script left out and this tool calls either side of.
POWER_15 = [32768 - BASE_2026_12_01 - 3, 32768 - BASE_2026_12_01 + 3]


def deployed_mod(root: Path, count: int) -> Path:
    folder = root / "deployed" / "common" / "scripted_effects"
    folder.mkdir(parents=True)
    (folder / "mine.txt").write_text("".join("te_mine_%d = { }\n" % n for n in range(count)), encoding="utf-8-sig")
    return root / "deployed"


class SpreadTest(unittest.TestCase):
    def test_the_spread_is_the_one_the_re_measure_called(self):
        for total, called in CALLED_2026_12_01.items():
            with self.subTest(total=total):
                extra = POWER_15 if total > 32768 else []
                self.assertEqual(probe.spread(total, BASE_2026_12_01), sorted(called + extra))

    def test_the_spread_sits_either_side_of_the_1_15_2_line_and_each_power_of_two(self):
        base, total = 1000, 140000
        picks = probe.spread(total, base)
        for line in (8190, 2 ** 14, 2 ** 15, 2 ** 16, 2 ** 17):
            with self.subTest(line=line):
                self.assertIn(line - base - probe.EITHER_SIDE, picks)
                self.assertIn(line - base + probe.EITHER_SIDE, picks)
        self.assertEqual((picks[0], picks[-1]), (0, total - base - 1))

    def test_too_few_dummies_is_refused(self):
        with self.assertRaises(probe.ProbeError):
            probe.dummies(BASE_2026_12_01 + probe.MIN_DUMMIES - 1, BASE_2026_12_01)
        self.assertEqual(probe.dummies(BASE_2026_12_01 + probe.MIN_DUMMIES, BASE_2026_12_01), probe.MIN_DUMMIES)


class WriteTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.deployed = deployed_mod(self.root, 40)
        self.folder = self.root / "te_hang_probe"

    def test_the_total_is_what_the_harness_counts(self):
        """The base, the throwaway mod and the overlay with the probe's setup, counted by `game_qa.effects.count` as
        a session counts them (deployed mod, `--add-mod`, overlay), come to the total asked for."""
        b = effects.budget()
        base = probe.base(self.deployed)
        self.assertEqual(base, b.VANILLA_EFFECTS + 40 + b.HARNESS_SLOTS_AND_FIXED + probe.SETUPS)
        for total in (base + probe.MIN_DUMMIES, 8195, 20000):
            with self.subTest(total=total):
                written = probe.write(self.folder, total, base)
                setup = Path(written["setup"]).read_text(encoding="utf-8")
                built = overlay.build(self.root / overlay.OVERLAY_NAME, {probe.SETUP_NAME: setup}, "1.15.3")
                counted = effects.count([("deployed", self.deployed), ("probe", self.folder), ("overlay", built.dir)])
                self.assertEqual(counted["total"], total)
                self.assertEqual(counted["by_source"]["probe"], written["dummies"])

    def test_each_dummy_has_a_body_of_its_own_and_the_setup_calls_the_spread(self):
        base = probe.base(self.deployed)
        written = probe.write(self.folder, base + 500, base)
        text = (self.folder / probe.EFFECTS_FILE).read_text(encoding="utf-8-sig")
        names = effects.budget().effect_names(text)
        self.assertEqual(len(names), 500)
        self.assertEqual(len(set(names)), 500)
        self.assertIn("te_hang_probe_00499 = { set_global_variable = { name = te_hang_probe_ran value = 500 } }",
                      text)
        setup = Path(written["setup"]).read_text(encoding="utf-8")
        for i in written["called"]:
            self.assertIn("%s = yes" % probe.name(i), setup)
            self.assertIn("dummy=%d want=%d ran=" % (i, i + 1), setup)
        self.assertEqual(setup.count("{"), setup.count("}"))
        self.assertIn("marker=", setup)
        values = (self.folder / probe.VALUES_FILE).read_text(encoding="utf-8-sig")
        self.assertEqual(values.strip(), "%s = %d" % (probe.MARKER, probe.MARKER_VALUE))
        meta = json.loads((self.folder / ".metadata" / "metadata.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["game_custom_data"], {"multiplayer_synchronized": True})

    def test_a_later_total_rewrites_the_mod(self):
        base = probe.base(self.deployed)
        probe.write(self.folder, base + 900, base)
        probe.write(self.folder, base + 10, base)
        text = (self.folder / probe.EFFECTS_FILE).read_text(encoding="utf-8-sig")
        self.assertEqual(len(effects.budget().effect_names(text)), 10)

    def test_a_deployed_mod_that_cannot_be_read_is_an_error(self):
        with self.assertRaises(probe.ProbeError):
            probe.base(self.root / "missing")


class PathsAndPlanTest(unittest.TestCase):
    def test_paths(self):
        self.assertEqual(probe.wsl_path(probe.DEFAULT_FOLDER), Path("/mnt/d/vic3_qa_variants/te_hang_probe"))
        self.assertEqual(probe.windows_path("/mnt/d/vic3_qa_variants/te_hang_probe"), probe.DEFAULT_FOLDER)
        self.assertEqual(probe.windows_path(probe.DEFAULT_FOLDER), probe.DEFAULT_FOLDER)

    def test_the_plan_gives_each_session_its_commands_and_the_rules(self):
        text = probe.plan([8195, 70000], 7147, Path("/deployed"), probe.DEFAULT_FOLDER, "GBR")
        self.assertIn("owner's go-ahead", text)
        self.assertIn("GAME_RUNNING", text)
        self.assertIn("no tests", text)
        self.assertEqual(text.count("VIC3_QA_EFFECT_CEILING=off python3 -m game_qa start --permission"), 2)
        self.assertIn("--add-mod 'D:\\vic3_qa_variants\\te_hang_probe'", text)
        self.assertIn("--setup hp=/mnt/d/vic3_qa_variants/te_hang_probe/te_hang_probe_setup.txt", text)
        for verb in ("enter-game", "run-setup hp", "read te_hang_probe_marker", "stop", "doctor"):
            self.assertIn("python3 -m game_qa " + verb, text)
        self.assertIn("--write 70000", text)
        self.assertIn("load_hung", text)

    def test_without_permission_nothing_is_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            deployed = deployed_mod(Path(tmp), 3)
            out = io.StringIO()
            with mock.patch.object(subprocess, "run", side_effect=AssertionError("launched")), \
                    contextlib.redirect_stdout(out):
                self.assertEqual(probe.main(["9000", "--deployed", str(deployed)]), 0)
        self.assertIn("Total 9,000", out.getvalue())


class JudgeTest(unittest.TestCase):
    def test_every_dummy_ran_its_own_body(self):
        lines = ["TE_HP total=8195 dummy=0 want=1 ran=1", "TE_HP total=8195 dummy=1038 want=1039 ran=1039",
                 "TE_HP total=8195 marker=42 want=42"]
        self.assertEqual(probe.judge(lines, [0, 1038]),
                         {"ok": True, "ran": 2, "wrong": [], "missing": [], "marker": "42"})

    def test_a_wrong_body_a_missing_line_or_no_marker_fails(self):
        lines = ["TE_HP total=8195 dummy=0 want=1 ran=NOTHING", "TE_HP total=8195 dummy=5 want=6 ran=7"]
        verdict = probe.judge(lines, [0, 5, 9])
        self.assertFalse(verdict["ok"])
        self.assertEqual([w["dummy"] for w in verdict["wrong"]], [0, 5])
        self.assertEqual(verdict["missing"], [9])
        self.assertIsNone(verdict["marker"])


class RunnerTest(unittest.TestCase):
    """The runner, with a fake `run` standing for the harness's CLI."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.deployed = deployed_mod(self.root, 5)
        self.calls = []

    def fake(self, hang_at=None):
        def run(argv, **kwargs):
            verb = argv[3]
            self.calls.append((verb, kwargs.get("env", {}).get("VIC3_QA_EFFECT_CEILING")))
            reply, code = {}, 0
            if verb == "start":
                setup = Path(argv[argv.index("--setup") + 1].split("=", 1)[1]).read_text(encoding="utf-8")
                self.lines = []
                for line in setup.splitlines():
                    if "want=" in line and "NOTHING" not in line and "marker=" not in line:
                        head = line.split('"')[1].split(" ran=")[0]
                        want = head.split("want=")[1]
                        self.lines.append("%s ran=%s" % (head, want))
                    elif "marker=" in line and "debug_log" in line:
                        self.lines.append(line.split('"')[1].split(" marker=")[0] + " marker=42 want=42")
                if hang_at is not None and "total=%d " % hang_at in setup:
                    reply, code = {"refused": "load_hung"}, 2
                else:
                    reply = {"effects": {"total": 0}}
            elif verb == "run-setup":
                reply = {"name": "hp", "lines": self.lines}
            elif verb == "read":
                reply = {"reads": [{"expr": probe.MARKER, "ok": True, "value": 42.0}]}
            elif verb == "stop":
                reply = {"outcome": "restored"}
            elif verb == "doctor":
                reply = {"ok": True}
            return subprocess.CompletedProcess(argv, code, stdout=json.dumps(reply), stderr="")
        return run

    def test_each_total_is_one_session_in_order_with_the_refusal_off_for_start(self):
        flag = self.root / "GAME_RUNNING"
        seen_flag = []
        run = self.fake()

        def watching(argv, **kwargs):
            seen_flag.append(flag.exists())
            return run(argv, **kwargs)
        results = probe.run_sessions([8195, 9000], "the owner's words", self.root / "out",
                                     folder=str(self.root / "te_hang_probe"), deployed=self.deployed, country="GBR",
                                     flag=flag, run=watching, log=lambda *_: None)
        self.assertEqual([c[0] for c in self.calls],
                         ["start", "enter-game", "run-setup", "read", "stop", "doctor"] * 2)
        self.assertEqual([c[1] for c in self.calls if c[0] == "start"], ["off", "off"])
        self.assertEqual([c[1] for c in self.calls if c[0] != "start"], [None] * 10)
        self.assertTrue(all(seen_flag))
        self.assertFalse(flag.exists())
        self.assertEqual([r["start"] for r in results], ["ok", "ok"])
        self.assertTrue(all(r["dummies_ran"]["ok"] for r in results), results)
        self.assertEqual([r["marker_read"] for r in results], [42.0, 42.0])
        self.assertTrue((self.root / "out" / "start_8195.json").is_file())

    def test_a_total_that_hangs_ends_the_series_after_its_stop(self):
        results = probe.run_sessions([8195, 9000, 12000], "the owner's words", self.root / "out",
                                     folder=str(self.root / "te_hang_probe"), deployed=self.deployed, country="GBR",
                                     run=self.fake(hang_at=9000), log=lambda *_: None)
        self.assertEqual([(r["total"], r["start"]) for r in results], [(8195, "ok"), (9000, "load_hung")])
        self.assertEqual([c[0] for c in self.calls][6:], ["start", "stop", "doctor"])


if __name__ == "__main__":
    unittest.main()
