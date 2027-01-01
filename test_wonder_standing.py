"""A wonder any country may build leaves the other countries' build lists once it stands (te_wonder_not_elsewhere)."""
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent


def read(path):
    return re.sub(r"#.*", "", (REPO / "common" / path).read_text(encoding="utf-8-sig"))


class WonderStandingTest(unittest.TestCase):
    def test_every_build_anywhere_wonder_is_guarded_and_marked(self):
        """Unique, and not held to one state region: each needs the guard, and the monthly mark the guard reads."""
        blocks = re.findall(r"^(building_wonder_\w+) = \{(.*?)^\}", read("buildings/08_zz_te_wonders.txt"), re.M | re.S)
        anywhere = {name for name, body in blocks if "unique = yes" in body and "state_region = s:" not in body}
        self.assertIn("building_wonder_svalbard_seed_vault", anywhere)
        guarded = {name for name, body in blocks if f"te_wonder_not_elsewhere = {{ BUILDING_TYPE = {name} }}" in body}
        marked = set(re.findall(r"te_wonder_mark_standing = \{ BUILDING_TYPE = (\w+) \}",
                                read("scripted_effects/te_wonder_standing_effects.txt")))
        self.assertEqual(anywhere, guarded)
        self.assertEqual(anywhere, marked)


if __name__ == "__main__":
    unittest.main()
