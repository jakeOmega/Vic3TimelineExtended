"""Every political movement the mod defines carries vanilla's suppression block and post-defeat damping (2026-12-04).

All 19 of vanilla's ideological movements (00_ideological_movements.txt), and 39 of its 41 movements of every kind,
carry two pieces the mod's own movements lacked until 2026-12-04:

- **The suppression and bolstering block, first in `pop_support_weight`.** While the country suppresses the movement,
  each pop's weight changes by suppression_base_value (5) times (-0.5 + country_suppression_attraction_factor); while
  it bolsters the movement, by bolstering_base_value (10) times (0.5 + country_bolster_attraction_factor). The
  multiplies after it scale it with the rest of the weight. Without it, suppressing or bolstering the movement changes
  nothing in its support, and the AI agendas' movement lists (te_ai_movement_strategies.txt) ask for nothing.
- **`add = movement_radicalism_suppressed_after_civil_war` in `additional_radicalism_factors`.** Up to -1 activism
  right after a lost civil war, fading over very_long_modifier_time (7,300 days). It reads
  this.days_since_movement_defeated, so it sits at movement scope, never inside `owner = { }`. Without it a beaten
  movement can radicalize again at once. Every vanilla movement carries it, last in 17 of the 19 ideological ones
  (the socialist and communist movements follow it with adds only). The mod's movements put it last, so nothing after
  it can scale it; the snapshot's merged form can't show a block's last entry, so vanilla is held only to the rest.

The checker runs both ways: vanilla's own movements pass (and its two without the block are caught), and fixtures
missing either piece, or holding one in the wrong place, fail. A mod movement may go without a piece only through
EXEMPT, and the test holds each exemption's reason to the file. docs/systems/mod_systems/social_movements.md § The
Mod's Political Movements; docs/guides/scripting_best_practices.md has the rule.
"""
import functools
import json
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser
from vanilla_parsed import decode

ROOT = Path(__file__).resolve().parent
MOD_DIR = ROOT / "common/political_movements"
VANILLA = ROOT / "vanilla_parsed/common/political_movements.json"

SUPPRESSION = "suppression and bolstering block"
DAMPING = "post-defeat damping"
DAMPING_VALUE = "movement_radicalism_suppressed_after_civil_war"
DAMPING_LINE = ("add", "=", DAMPING_VALUE)

# Vanilla's ideological movements, the 19 of 00_ideological_movements.txt.
VANILLA_IDEOLOGICAL = (
    "movement_anti_slavery", "movement_pro_slavery", "movement_royalist_absolutist",
    "movement_royalist_constitutional", "movement_labor", "movement_socialist", "movement_anarchist",
    "movement_communist", "movement_fascist", "movement_corporatist", "movement_liberal", "movement_radical",
    "movement_nihilist", "movement_positivist", "movement_land_reform", "movement_feminist", "movement_reactionary",
    "movement_modernizer", "movement_anti_communist",
)
# Vanilla's own two movements without the suppression block: the Carlist and Miguelist succession movements
# (04_country_specific_ideological_movements.txt). They carry the damping line, as every vanilla movement does.
VANILLA_WITHOUT_SUPPRESSION = {"movement_carlist", "movement_miguelist"}

# A mod movement may go without one of the two pieces only here, with its reason. Each kind of reason has a check in
# ModMovementTests.test_each_exemption_still_holds; a new kind needs one there.
EXEMPT = {
    ("movement_anti_war", DAMPING): "it starts no civil war (its revolution and secession are both always = no), so "
                                    "it is never defeated in one",
}


def items(node):
    """(key, operator, value) for each entry of a block. Reads the parser's ordered form (a dict, or a list of one-key
    dicts where a key repeats) in file order, and the snapshot's merged form (a key's repeats in one list) grouped by
    key: there, only the first entry of a block is sure to be the file's first."""
    if isinstance(node, list):
        for part in node:
            if isinstance(part, dict):
                yield from items(part)
        return
    if isinstance(node, dict):
        for key, value in node.items():
            for op, inner in value if isinstance(value, list) else [value]:
                yield key, op, inner


def field(block, key):
    return next((value for k, _, value in items(block) if k == key), None)


def mentions(node, word):
    if isinstance(node, tuple):
        return mentions(node[1], word)
    if isinstance(node, dict):
        return any(key == word or mentions(value, word) for key, value in node.items())
    if isinstance(node, list):
        return any(mentions(value, word) for value in node)
    return node == word


def render(node):
    """A parsed block back to script, for the fixtures."""
    if isinstance(node, (dict, list)):
        return "{ " + " ".join(f"{key} {op} {render(value)}" for key, op, value in items(node)) + " }"
    return node


def parse(text):
    parser = ParadoxFileParser()
    return parser.parse_object(parser.tokenize("{" + text + "}"))[0]


@functools.lru_cache(maxsize=None)
def vanilla_movements():
    raw = json.loads(VANILLA.read_text(encoding="utf-8"))
    return {name: decode(body)[1] for name, body in raw.items()}


@functools.lru_cache(maxsize=None)
def reference():
    """Vanilla's suppression and bolstering block: the first entry of the liberal movement's pop_support_weight. The
    vanilla tests hold every other vanilla movement that has one to the same block."""
    key, op, block = next(items(field(vanilla_movements()["movement_liberal"], "pop_support_weight")))
    assert (key, op) == ("if", "="), (key, op)
    return block


@functools.lru_cache(maxsize=None)
def mod_movements():
    """Every top-level entry of the mod's movement files: name -> (body, whether it is an INJECT)."""
    out = {}
    for path in sorted(MOD_DIR.glob("*.txt")):
        for key, _, body in items(parse(path.read_text(encoding="utf-8-sig"))):
            directive, _, name = key.rpartition(":")
            out[name] = (body, "INJECT" in directive)
    return out


def problems(body, *, ordered=True, inject=False):
    """What a movement lacks of vanilla's two pieces, as {piece: why}. `ordered` is False for the snapshot's merged
    form, where a block's last entry is not known. An INJECT keeps vanilla's blocks unless it restates one, so only a
    restated block is checked."""
    found = {}
    weight = field(body, "pop_support_weight")
    if weight is None:
        if not inject:
            found[SUPPRESSION] = "there is no pop_support_weight"
    else:
        entries = list(items(weight))
        if not entries or entries[0] != ("if", "=", reference()):
            if ("if", "=", reference()) in entries:
                found[SUPPRESSION] = "it is not the first entry of pop_support_weight"
            else:
                found[SUPPRESSION] = "pop_support_weight has no block equal to vanilla's"
    factors = field(body, "additional_radicalism_factors")
    if factors is None:
        if not inject:
            found[DAMPING] = "there is no additional_radicalism_factors"
    else:
        entries = list(items(factors))
        if DAMPING_LINE not in entries:
            found[DAMPING] = ("it sits inside a scope block, where this.days_since_movement_defeated is not the "
                              "movement's" if mentions(factors, DAMPING_VALUE)
                              else "additional_radicalism_factors has no such line")
        elif any(mentions(value, DAMPING_VALUE) for _, _, value in entries if isinstance(value, (dict, list))):
            found[DAMPING] = "it also sits inside a scope block"
        elif ordered and entries[-1] != DAMPING_LINE:
            found[DAMPING] = "it is not the last entry of additional_radicalism_factors"
    return found


def can_start_civil_war(body):
    """False only when every civil war type the movement scripts is `possible = { always = no }`."""
    for kind in ("revolution", "secession"):
        block = field(body, kind)
        if block is None:
            continue
        possible = field(block, "possible")
        if possible is None or list(items(possible)) != [("always", "=", "no")]:
            return True
    return False


class VanillaTests(unittest.TestCase):
    def test_the_reference_is_the_suppression_block(self):
        for word in ("is_being_suppressed", "is_being_bolstered", "suppression_base_value", "bolstering_base_value",
                     "owner.modifier:country_suppression_attraction_factor",
                     "owner.modifier:country_bolster_attraction_factor", '"concept_suppressed"',
                     '"concept_bolstered"'):
            self.assertTrue(mentions(reference(), word), word)

    def test_vanillas_ideological_movements_pass(self):
        movements = vanilla_movements()
        for name in VANILLA_IDEOLOGICAL:
            with self.subTest(name):
                self.assertEqual(field(movements[name], "category"), "movement_category_ideological")
                self.assertEqual(problems(movements[name], ordered=False), {})

    def test_every_vanilla_movement_passes_but_the_two_without_the_block(self):
        # The checker catches a real omission: the two vanilla movements written without the block, and only them.
        movements = vanilla_movements()
        self.assertGreaterEqual(len(movements), 41)
        for name, body in movements.items():
            with self.subTest(name):
                expected = {SUPPRESSION} if name in VANILLA_WITHOUT_SUPPRESSION else set()
                self.assertEqual(set(problems(body, ordered=False)), expected)


FIXTURE = """
	category = movement_category_ideological
	pop_support_weight = {{
		{first}
		add = {{ value = 3 desc = "POP_BASE_SUPPORT" }}
		multiply = {{ desc = "POP_LITERACY" value = literacy_rate add = 0.10 }}
		{later}
	}}
	revolution = {{ possible = {{ political_movement_support >= 0.05 }} }}
"""
FIXTURE_FACTORS = """
	additional_radicalism_factors = {{
		owner = {{
			{inside}
			if = {{ limit = {{ is_at_war = yes }} add = {{ value = 0.25 desc = "AT_WAR" }} }}
		}}
		{last}
	}}
"""

LINE = "add = " + DAMPING_VALUE


def block_text():
    return "if = " + render(reference())


def fixture(first=None, later="", inside="", last=LINE, factors=True):
    """A movement's body in vanilla's shape; each argument moves or drops one piece."""
    text = FIXTURE.format(first=block_text() if first is None else first, later=later)
    if factors:
        text += FIXTURE_FACTORS.format(inside=inside, last=last)
    return parse(text)


class FixtureTests(unittest.TestCase):
    def test_vanillas_shape_passes(self):
        self.assertEqual(problems(fixture()), {})

    def test_no_damping_line_fails(self):
        self.assertIn("no such line", problems(fixture(last=""))[DAMPING])

    def test_a_damping_line_inside_owner_fails(self):
        self.assertIn("inside a scope block", problems(fixture(inside=LINE, last=""))[DAMPING])

    def test_a_damping_line_both_inside_and_outside_fails(self):
        self.assertIn("also", problems(fixture(inside=LINE))[DAMPING])

    def test_a_damping_line_before_another_entry_fails(self):
        self.assertIn("not the last", problems(fixture(last=LINE + " add = 0.1"))[DAMPING])

    def test_no_additional_radicalism_factors_fails(self):
        self.assertIn("no additional_radicalism_factors", problems(fixture(factors=False))[DAMPING])

    def test_no_suppression_block_fails(self):
        self.assertIn("no block equal", problems(fixture(first=""))[SUPPRESSION])

    def test_a_suppression_block_after_a_multiply_fails(self):
        found = problems(fixture(first="", later=block_text()))
        self.assertIn("not the first entry", found[SUPPRESSION])

    def test_a_suppression_block_with_other_figures_fails(self):
        changed = block_text().replace("value = -0.5", "value = -0.25")
        self.assertNotEqual(changed, block_text())
        self.assertIn("no block equal", problems(fixture(first=changed))[SUPPRESSION])

    def test_an_inject_is_checked_only_on_the_blocks_it_restates(self):
        self.assertEqual(problems(parse("category = movement_category_ideological"), inject=True), {})
        found = problems(parse("pop_support_weight = { add = 3 }"), inject=True)
        self.assertEqual(set(found), {SUPPRESSION})

    def test_who_can_start_a_civil_war(self):
        self.assertTrue(can_start_civil_war(fixture()))
        self.assertFalse(can_start_civil_war(parse(
            "revolution = { possible = { always = no } } secession = { possible = { always = no } }")))
        self.assertFalse(can_start_civil_war(parse("revolution = { possible = { always = no } }")))
        self.assertTrue(can_start_civil_war(parse("revolution = { weight = { value = 1 } }")))
        self.assertTrue(can_start_civil_war(parse(
            "revolution = { possible = { always = no } } secession = { possible = { scope:clout <= 0 } }")))


class ModMovementTests(unittest.TestCase):
    def test_the_files_are_read(self):
        movements = mod_movements()
        for name in ("movement_environmental", "movement_civil_rights", "movement_anti_war", "movement_transhumanist"):
            self.assertIn(name, movements)

    def test_every_mod_movement_carries_both_pieces(self):
        failures = []
        for name, (body, inject) in sorted(mod_movements().items()):
            for piece, why in sorted(problems(body, inject=inject).items()):
                if (name, piece) not in EXEMPT:
                    failures.append(f"{name}: {piece}: {why}")
        self.assertEqual(failures, [], "Copy vanilla's form (any movement in vanilla's 00_ideological_movements.txt, "
                                       "or movement_environmental): the suppression block first in "
                                       "pop_support_weight, `add = movement_radicalism_suppressed_after_civil_war` "
                                       "last in additional_radicalism_factors and outside owner = { }. A movement "
                                       "that must go without one needs an EXEMPT entry with its reason.")

    def test_each_exemption_still_holds(self):
        movements = mod_movements()
        for (name, piece), reason in EXEMPT.items():
            with self.subTest(name=name, piece=piece):
                self.assertTrue(reason)
                self.assertIn(name, movements, "the exempted movement is gone: drop its EXEMPT entry")
                body, inject = movements[name]
                self.assertIn(piece, problems(body, inject=inject), "the movement now has it: drop the EXEMPT entry")
                if piece == DAMPING:
                    self.assertFalse(can_start_civil_war(body),
                                     f"{name} can now start a civil war: give it the damping line and drop the "
                                     "EXEMPT entry")
                else:
                    self.fail(f"no check for an exemption from the {piece}: add one here")

    def test_the_damping_lines_reason_is_written_in_the_file(self):
        # The exempted movement says in its own block why the line is not there.
        text = (MOD_DIR / "new_ideological_movements.txt").read_text(encoding="utf-8-sig")
        start = text.index("movement_anti_war = {")
        block = text[start:text.index("\n}\n", start)]
        self.assertIn("No movement_radicalism_suppressed_after_civil_war", block)
        self.assertIn("test_movement_vanilla_parity.py exempts it", block)


if __name__ == "__main__":
    unittest.main()
