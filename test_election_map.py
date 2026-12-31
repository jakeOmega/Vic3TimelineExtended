"""The Elections maps (selectors 120 and 121, te_election_map_effects.txt): the figures the count takes from the game's files
still match them, and every profession, group and party type it needs is covered."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VALUES = ROOT / "common/script_values/te_election_map_values.txt"
EFFECTS = ROOT / "common/scripted_effects/te_election_map_effects.txt"
GROUPS = ("landowners", "devout", "rural_folk", "industrialists", "petty_bourgeoisie", "trade_unions", "intelligentsia",
          "armed_forces")


def text(path):
    return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))


def body(source, name):
    return re.search(rf"^{name} = \{{\n(.*?)^\}}", source, re.M | re.S).group(1)


def leans():
    return {(g, k): float(v) for g, k, v in
            re.findall(rf"^te_el_a_({'|'.join(GROUPS)})_(\w+) = ([\d.]+)$", text(VALUES), re.M)}


def pop_rows():
    """Pop type -> its row of the walk's ladder: (profession, base, literacy, multiplier, free)."""
    return {m[0]: (m[1], float(m[2]), float(m[3]), m[4], m[5]) for m in re.findall(
        r"is_pop_type = (\w+) \}\s*te_el_add = \{ K = (\w+) B = ([\d.]+) L = ([\d.]+) M = (\w+) F = (\w+) \}",
        text(EFFECTS))}


class CountTest(unittest.TestCase):
    def test_wealth_gives_the_strength_the_buy_packages_do(self):
        packages = text(ROOT / "common/buy_packages/00_buy_packages.txt")
        steps = {int(w): float(s) for w, s in
                 re.findall(r"^wealth_(\d+) = \{\s*political_strength = ([\d.]+)", packages, re.M)}
        self.assertEqual(len(steps), 200)
        ladder = [(int(b) if b else 10 ** 9, int(a), float(m), float(x)) for b, a, m, x in re.findall(
            r"(?:limit = \{ wealth < (\d+) \}\s*)?subtract = (\d+)\s*multiply = ([\d.]+)\s*add = ([\d.]+)",
            body(text(VALUES), "te_el_wealth_strength"))]
        self.assertEqual(len(ladder), 18)
        for wealth, strength in steps.items():
            _, start, slope, base = next(row for row in ladder if wealth < row[0])
            self.assertLess(abs((wealth - start) * slope + base - strength), 0.06 * strength + 1, f"wealth {wealth}")

    def test_every_pop_type_has_its_engagement(self):
        rows = pop_rows()
        checked = 0
        for path in (ROOT / "common/pop_types").glob("*.txt"):
            for name, block in re.findall(r"^(\w+) = \{\n(.*?)^\}", text(path), re.M | re.S):
                base = re.search(r"political_engagement_base = ([\d.]+)", block)
                literacy = re.search(r"political_engagement_literacy_factor = ([\d.]+)", block)
                self.assertIn(name, rows)
                self.assertEqual(rows[name][1:3], (float(base[1]), float(literacy[1])), name)
                self.assertEqual("political_agitation" in block, rows[name][3] != "none", name)
                checked += 1
        self.assertGreater(checked, 10)
        self.assertEqual([n for n, r in rows.items() if r[4] == "unfree"], ["slaves"])

    def test_a_professions_strength_leaves_its_votes_out(self):
        """The groups' shares it is fitted to (ig_state_pol_strength_share) are wealth alone."""
        added = re.findall(r"te_el_s_\$K\$\s*add = (local_var:\w+|\{[^}]*\})", body(text(EFFECTS), "te_el_add"))
        self.assertEqual(len(added), 1)
        self.assertIn("te_el_wealth_strength", added[0])
        self.assertNotIn("te_el_vote", added[0])
        # It scales every profession alike, and at 0 it would blank the map
        self.assertNotIn("state_political_strength_from_wealth_mult", text(EFFECTS))

    def test_every_profession_leans_somewhere(self):
        table = leans()
        professions = {row[0] for row in pop_rows().values()}
        self.assertEqual(set(table), {(g, k) for g in GROUPS for k in professions})
        self.assertGreater(min(table.values()), 0)
        for effect, keys in (("te_el_group", professions), ("te_el_profession", GROUPS)):
            read = re.findall(r"te_el_a_(\w+|\$G\$_\w+|\w+_\$K\$) ", body(text(EFFECTS), effect))
            self.assertEqual(len(read), len(keys), effect)

    def test_the_fit_matches_both_totals(self):
        """The script's own turns, in the engine's five decimals: the groups' strengths and the professions' both come out."""
        table = leans()
        professions = sorted({row[0] for row in pop_rows().values()})
        strengths = {k: 100 * (i + 1) / sum(range(1, len(professions) + 1)) for i, k in enumerate(professions)}
        wanted = dict(zip(GROUPS, (4, 13, 22, 9, 18, 21, 8, 5)))
        r = dict(strengths)
        for _ in range(4):
            c = {g: round(wanted[g] / sum(r[k] * table[g, k] for k in professions), 5) for g in GROUPS}
            r = {k: round(strengths[k] / sum(c[g] * table[g, k] for g in GROUPS), 5) for k in professions}
        for g in GROUPS:
            self.assertAlmostEqual(c[g] * sum(r[k] * table[g, k] for k in professions), wanted[g], delta=1.0, msg=g)

    def test_every_party_type_has_a_color(self):
        types = re.findall(r"is_party_type = (\w+) \}\s*value = (\d+)", body(text(VALUES), "te_el_party_code"))
        self.assertEqual([int(n) for _, n in types], list(range(1, 15)))
        own = {m for p in (ROOT / "common/parties").glob("*.txt") for m in re.findall(r"^(\w+_party) = ", text(p), re.M)}
        self.assertLessEqual(own - {"revolutionary_party"}, {t for t, _ in types})
        colors = text(ROOT / "common/named_colors/te_journal_map_colors.txt")
        for n in range(1, 15):
            self.assertRegex(colors, rf"te_jmap_el_{n} = hsv360")
            self.assertRegex(colors, rf"te_jmap_el_{n}_pale = hsv360")

    def test_a_result_is_kept_whole(self):
        effects = text(EFFECTS)
        cleared = set(re.findall(r"V = (te_el_r_\w+)", body(effects, "te_el_keep_clear")))
        kept = {v.replace("$N$", str(n)) for n in range(1, 6)
                for v in re.findall(r"name = (te_el_r_[\w$]+)", body(effects, "te_el_keep") + body(effects, "te_el_election"))}
        self.assertEqual(cleared, kept - {"te_el_r_year"})


if __name__ == "__main__":
    unittest.main()
