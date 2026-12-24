"""The mod's copy of vanilla's `formation.17` has to win over vanilla's.

An event has no INJECT, so the mod restates the generic "a nation has emerged"
popup with India and Indonesia left out (they get their own events). Of two
events with one id the game keeps the one whose file it lists first: the files
in `events/` itself from A to Z, then the folders inside it. The copy lost to
vanilla's until 2026-12-24 because its file sorted after vanilla's.
"""
import os
import re
import unittest

from game_log_reader import LogEntry, load_mod_noise_registry, tag_vanilla_bugs
from path_constants import mod_path

VANILLA_FILE = "misc_unifications.txt"
OVERRIDE = "00_te_formation_overrides.txt"
SOURCE = "jomini_eventmanager.cpp:440"


def read(*parts):
    with open(os.path.join(mod_path, *parts), encoding="utf-8-sig") as f:
        return f.read()


class FormationOverrideTests(unittest.TestCase):
    def test_the_copy_sorts_before_vanillas_file(self):
        holders = []
        for folder, _, names in os.walk(os.path.join(mod_path, "events")):
            for name in names:
                path = os.path.relpath(os.path.join(folder, name), mod_path)
                if name.endswith(".txt") and re.search(r"^formation\.17\s*=", read(path), re.M):
                    holders.append(path.replace(os.sep, "/"))
        self.assertEqual(holders, [f"events/{OVERRIDE}"])
        self.assertLess(OVERRIDE, VANILLA_FILE)

    def test_the_countries_with_their_own_event_are_left_out(self):
        nor = re.search(r"NOR = \{(.*?)\n\t\t\}", read("events", OVERRIDE), re.S).group(1)
        dispatcher = read("common", "on_actions", "extra_on_actions.txt")
        dispatcher = re.search(r"^te_bespoke_formation_dispatcher = \{.*?^\}", dispatcher, re.S | re.M).group(0)
        tags = re.findall(r"c:(\w+) \?= this", dispatcher)
        self.assertEqual(sorted(tags), ["BHA", "NUS"])
        for tag in tags:
            self.assertIn(f"c:{tag} ?= THIS", nor)

    def test_triage_hides_the_notice_only_while_the_mods_copy_wins(self):
        _, by_basename, by_source, _ = load_mod_noise_registry(
            os.path.join(mod_path, "docs", "audits", "mod_known_noise.md"))
        mod, vanilla = f"events/{OVERRIDE}:25", f"events/{VANILLA_FILE}:1087"
        for new, previous, hidden in ((mod, vanilla, True), (vanilla, mod, False)):
            entry = LogEntry(
                time="00:00:01", source=SOURCE,
                message=f"Duplicated event ID 'formation.17' found. New Location: '{new}', "
                        f"Previous Location: '{previous}'")
            tag_vanilla_bugs([entry], by_basename, by_source)
            self.assertEqual(entry.vanilla_bug_ref is not None, hidden, entry.message)


if __name__ == "__main__":
    unittest.main()
