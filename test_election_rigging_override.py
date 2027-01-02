"""The mod's copy of vanilla's `caciquismo.2` (rigging an election), docs/systems/mod_systems/election_rigging.md.

The AI rigs only for a party in government, and rarely where speech is free. The
file has to sort before vanilla's, or the game keeps vanilla's copy.
"""
import os
import re
import unittest

from game_log_reader import LogEntry, load_mod_noise_registry, tag_vanilla_bugs
from path_constants import mod_path

OVERRIDE = "events/00_te_election_rigging_overrides.txt"
VANILLA_FILE = "events/iberia_events/ip4_election_rigging.txt"


def read(path):
    with open(os.path.join(mod_path, path), encoding="utf-8-sig") as f:
        return f.read()


class ElectionRiggingOverrideTests(unittest.TestCase):
    def setUp(self):
        text = read(OVERRIDE)
        self.options = re.split(r"(?m)^\toption = \{", text)[1:]
        self.rigged = [o for o in self.options if "momentum_utterly_fraudulent" in o]

    def test_only_one_copy_and_in_the_events_folder_itself(self):
        holders = []
        for folder, _, names in os.walk(os.path.join(mod_path, "events")):
            for name in names:
                path = os.path.relpath(os.path.join(folder, name), mod_path).replace(os.sep, "/")
                if name.endswith(".txt") and re.search(r"^caciquismo\.2\s*=", read(path), re.M):
                    holders.append(path)
        self.assertEqual(holders, [OVERRIDE])

    def test_every_rigged_option_weighs_its_own_party_and_the_speech_laws(self):
        self.assertEqual((len(self.options), len(self.rigged)), (7, 5))
        for option in self.rigged:
            party = re.search(r"scope:(party_\d_scope) \?= \{\s*add_momentum = momentum_utterly_fraudulent", option)[1]
            weights = option[:option.index("add_momentum")]
            self.assertRegex(
                weights, r"NOT = \{ scope:" + party + r" \?= \{ any_member = \{ is_in_government = yes \} \} \} \}\s*"
                r"factor = 0\n")
            self.assertRegex(weights, r"law_type:law_right_of_assembly \}\s*factor = 0\.3\n")
            self.assertRegex(weights, r"law_type:law_protected_speech \}\s*factor = 0\.1\n")
            # A factor scales only what stands above it.
            self.assertLess(weights.rindex("add = -1"), weights.index("factor = 0"))

    def test_triage_hides_the_notice_only_while_the_mods_copy_wins(self):
        _, by_basename, by_source, _ = load_mod_noise_registry(
            os.path.join(mod_path, "docs", "audits", "mod_known_noise.md"))
        mod, vanilla = f"{OVERRIDE}:31", f"{VANILLA_FILE}:369"
        for new, previous, hidden in ((mod, vanilla, True), (vanilla, mod, False)):
            entry = LogEntry(
                time="00:00:01", source="jomini_eventmanager.cpp:440",
                message=f"Duplicated event ID 'caciquismo.2' found. New Location: '{new}', "
                        f"Previous Location: '{previous}'")
            tag_vanilla_bugs([entry], by_basename, by_source)
            self.assertEqual(entry.vanilla_bug_ref is not None, hidden, entry.message)


if __name__ == "__main__":
    unittest.main()
