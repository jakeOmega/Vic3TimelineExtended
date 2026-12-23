"""Who hears of another country's space milestone by popup, and who by notification (owner, 2026-12-23)."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MILESTONES = ("suborbital", "orbital", "moon_landing", "probe", "moon_base", "mars_landing", "interstellar_probe")


def _read(*parts):
    return ROOT.joinpath(*parts).read_text(encoding="utf-8-sig")


class MilestoneNoticeTest(unittest.TestCase):
    def test_popup_for_a_stake_and_a_notification_otherwise(self):
        effects = " ".join(_read("common", "scripted_effects", "space_race_effects.txt").split())
        self.assertIn("limit = { sr_milestone_notice_is_popup = { MILESTONE = $MILESTONE$ } }", effects)
        self.assertIn("else = { post_notification = sr_milestone_$MILESTONE$_abroad_notice }", effects)

    def test_every_milestone_has_its_program_test_and_its_notice(self):
        triggers = _read("common", "scripted_triggers", "space_race_triggers.txt")
        messages = _read("common", "messages", "extra_messages.txt")
        loc = _read("localization", "english", "te_notifications_l_english.yml")
        for m in MILESTONES:
            self.assertRegex(triggers, rf"(?m)^sr_own_program_at_{m} = ")
            self.assertRegex(messages, rf"(?m)^sr_milestone_{m}_abroad_notice = ")
            for part in ("name", "desc", "tooltip"):
                self.assertRegex(loc, rf"(?m)^ notification_sr_milestone_{m}_abroad_notice_{part}:0 ")


if __name__ == "__main__":
    unittest.main()
