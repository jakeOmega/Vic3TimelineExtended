"""The mod's way round a vanilla crash in the paved road update, and the signal to review it.

With Paved Roads researched, the engine rebuilds a state's road connections when
its infrastructure crosses NTravelNetwork's PAVED_ROAD_MIN_INFRASTRUCTURE. That
runs inside the parallel state update and appends to a list without a lock, so
two states crossing on one day can corrupt the heap (RVA 0x4404880 on 1.15.3;
docs/vanilla/vanilla_known_bugs.md, "Vanilla bugs the mod fixes").
common/defines/te_vanilla_paved_road_crash_fix.txt puts the threshold out of reach.

The bug is in the exe, so the script snapshot can't show it fixed. This fails when
a vanilla patch changes the define or the technology instead: read the patch notes
and review the fix then.

Run: python3 -m unittest test_vanilla_paved_road_crash_fix -v
"""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VANILLA = ROOT / "vanilla_parsed/defines.json"
DEFINES = ROOT / "common/defines"
FIX = DEFINES / "te_vanilla_paved_road_crash_fix.txt"
KNOWN_BUGS = ROOT / "docs/vanilla/vanilla_known_bugs.md"
KEY = "PAVED_ROAD_MIN_INFRASTRUCTURE"

# The engine keeps numbers as 64-bit fixed point with five decimals.
FIXED_POINT_MAX = 2**63 / 100_000


def find(node, key):
    """The first value under `key` anywhere in a nested dict or list."""
    if isinstance(node, dict):
        if key in node:
            return node[key]
        node = node.values()
    elif not isinstance(node, list):
        return None
    for child in node:
        found = find(child, key)
        if found is not None:
            return found
    return None


class TestPavedRoadCrashFix(unittest.TestCase):
    def test_vanilla_is_what_the_fix_was_written_for(self):
        network = find(json.loads(VANILLA.read_text(encoding="utf-8")), "NTravelNetwork")
        self.assertIsNotNone(network, "vanilla has no NTravelNetwork defines now: review the mod's fix")
        self.assertIn("500.0", json.dumps(find(network, KEY)), "vanilla changed the threshold: review the mod's fix")
        self.assertIn("paved_roads", json.dumps(find(network, "PAVED_ROAD_TECH")),
                      "vanilla changed the paved road technology: review the mod's fix")

    def test_the_threshold_is_out_of_reach_and_set_once(self):
        found = [(path.name, float(value)) for path in sorted(DEFINES.glob("*.txt"))
                 for value in re.findall(rf"(?m)^\s*{KEY}\s*=\s*([\d.]+)", path.read_text(encoding="utf-8-sig"))]
        self.assertEqual([name for name, _ in found], [FIX.name])
        self.assertGreaterEqual(found[0][1], 100_000)
        self.assertLess(found[0][1], FIXED_POINT_MAX)

    def test_known_bugs_row(self):
        self.assertIn(KEY, KNOWN_BUGS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
