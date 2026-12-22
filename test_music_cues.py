"""Music at the big moments (#1439): every cue is one of the base game's mood tracks."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# game/music/music.txt, 1.15.3: mx_mood_tr_01 to mx_mood_tr_20. A DLC's tracks
# would be missing for a player without it.
BASE_TRACKS = {f"mx_mood_tr_{n:02d}" for n in range(1, 21)}
# How often each file calls the helper: one line per moment.
CALLS = {
    "events/nuclear_weapon_events.txt": 2,
    "events/space_race_events.txt": 1,
    "events/world_war_events.txt": 1,
    "events/environmentalism_events.txt": 3,
}


class MusicCues(unittest.TestCase):
    def test_every_moment_plays_a_base_game_track(self):
        for name, count in CALLS.items():
            text = (ROOT / name).read_text(encoding="utf-8-sig")
            cues = re.findall(r"te_play_music_cue = \{ CUE = (\w+) \}", text)
            self.assertEqual(len(cues), count, name)
            self.assertLessEqual(set(cues), BASE_TRACKS, name)

    def test_only_the_helper_plays_music(self):
        """The guard on the player lives in the helper, so nothing else calls the effect."""
        hits = [
            p.relative_to(ROOT).as_posix()
            for folder in ("common", "events")
            for p in (ROOT / folder).rglob("*.txt")
            if re.search(r"(?<!te_)play_music_cue = ", p.read_text(encoding="utf-8-sig"))
        ]
        self.assertEqual(hits, ["common/scripted_effects/extra_effects.txt"])


if __name__ == "__main__":
    unittest.main()
