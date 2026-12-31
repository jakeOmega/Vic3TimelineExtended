"""Interest group attraction against expectations: the pop_weight generator
(scripts/generators/gen_ig_attraction.py), the file it wrote, its coefficients,
the three laws and the loc. Design:
docs/superpowers/specs/2026-11-28-ig-attraction-expectations-design.md.

The arithmetic tests run the generated pop_weight through a small evaluator
(`evaluate`) that follows a script value's steps in order, for pops described
as dicts, so the design's figures are held offline: a pop below the cap is
exactly vanilla, a clerk at SoL 30 reads Clerks 85 and Non-Agricultural
Employment 20, and the bust, boom and per-pop terms come to what the design
says. Vanilla's lines come from the committed file through g.unrestate, the
same lines test_restated_lines_are_vanillas holds to the snapshot."""

import json
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts", "generators"))

import gen_ig_attraction as g  # noqa: E402
import vanilla_parsed  # noqa: E402
from format_paradox_tabs import format_text  # noqa: E402
from ig_feminism import field_lines  # noqa: E402
from paradox_file_parser import ParadoxFileParser  # noqa: E402

COMMITTED = os.path.join(ROOT, g.OUTPUT_RELPATH)
VALUES = os.path.join(ROOT, g.VALUES_RELPATH)
SNAPSHOT = os.path.join(ROOT, "vanilla_parsed", "common", "interest_groups.json")
LAWS = os.path.join(ROOT, "common", "laws", "extra_laws.txt")
LOC_DIR = os.path.join(ROOT, "localization", "english")
PB = "ig_petty_bourgeoisie"
TU = "ig_trade_unions"
INT = "ig_intelligentsia"
DEV = "ig_devout"
EFFECTS = os.path.join(ROOT, "common", "scripted_effects", "te_ig_attraction_effects.txt")

# The design's numbers (§§ 6.1-6.3), which te_ig_attraction_values.txt carries.
DESIGN_VALUES = {
    g.REF_LOWER: 10,
    g.REF_MIDDLE: 20,
    g.BUST_PB: 10,
    g.BUST_TU: 10,
    g.BOOM_PB: 2,
    g.BUST_CAP: 15,
    g.BOOM_CAP: 10,
    g.PER_POP: 0.25,
    "te_ig_attraction_edu_half": 3,
    g.EDUCATED: 200,
    g.LEFT_BEHIND: 200,
    g.MINORITY: 6,
    g.MINORITY_CAP: 3,
    g.CLERGY: 25,
    "te_ig_attraction_clergy_full": 0.002,
}

# The design's law modifiers (§ 6.4).
DESIGN_LAWS = {
    "law_pro_labor_ministry_of_labor": {
        "interest_group_ig_petty_bourgeoisie_pop_attraction_mult": -0.15,
        "interest_group_ig_trade_unions_pop_attraction_mult": 0.15,
    },
    "law_pro_capital_ministry_of_labor": {
        "interest_group_ig_petty_bourgeoisie_pop_attraction_mult": 0.10,
        "interest_group_ig_industrialists_pop_attraction_mult": 0.10,
    },
    "law_trust_busting": {
        "interest_group_ig_petty_bourgeoisie_pop_attraction_mult": 0.15,
    },
}


def _read(path):
    with open(path, encoding="utf-8-sig") as file:
        return file.read()


def _norm(value):
    return json.dumps(vanilla_parsed.encode(value), sort_keys=True)


def _script_values():
    values = {}
    for line in _read(VALUES).splitlines():
        match = re.match(r"^(\w+)\s*=\s*(-?[\d.]+)\s*(#.*)?$", line)
        if match:
            values[match.group(1)] = float(match.group(2))
    return values


# ---------------------------------------------------------------------------
# A small evaluator for a pop_weight, in step order
# ---------------------------------------------------------------------------

AGRICULTURE = {"bg_agriculture", "bg_ranching", "bg_plantations"}


def _entries(block):
    """A parsed block's (key, operator, value) entries in order."""
    if isinstance(block, dict):
        items = list(block.items())
    else:
        items = [next(iter(entry.items())) for entry in block]
    return [(key, value[0], value[1]) for key, value in items]


def _compare(left, operator, right):
    right = float(right)
    return {
        ">": left > right,
        ">=": left >= right,
        "<": left < right,
        "<=": left <= right,
        "=": left == right,
    }[operator]


def _country_trigger(country, key, operator, value):
    if key in ("has_law_or_variant", "has_law"):
        return value.split(":", 1)[1] in country.get("laws", ())
    if key == "has_variable":
        return value in country.get("vars", {})
    if key.startswith("var:"):
        name = key[len("var:"):]
        if name not in country.get("vars", {}):
            raise AssertionError(f"read of unset variable {name}")
        return _compare(country["vars"][name], operator, value)
    if key == "has_technology_researched":
        return value in country.get("techs", ())
    if key == "country_has_primary_culture" or key.startswith("c:"):
        return False
    if key == "is_country_type":
        return country.get("type") == value
    raise AssertionError(f"unknown country trigger {key}")


def _all(pop, block, trigger):
    return all(trigger(pop, k, o, v) for k, o, v in _entries(block))


def _pop_trigger(pop, key, operator, value):
    if key in ("AND", "limit"):
        return _all(pop, value, _pop_trigger)
    if key == "OR":
        return any(_pop_trigger(pop, k, o, v) for k, o, v in _entries(value))
    if key in ("NOR", "NOT"):
        return not any(_pop_trigger(pop, k, o, v) for k, o, v in _entries(value))
    if key == "strata":
        return pop["strata"] == value
    if key == "standard_of_living":
        return _compare(pop["sol"], operator, value)
    if key == "is_pop_type":
        return pop["type"] == value
    if key == "pop_employment_building_group":
        return pop["group"] == value
    if key == "pop_typically_counts_as_middle_strata":
        return pop.get("typically_middle", pop["strata"] == "middle") == (value == "yes")
    if key in ("pop_radical_fraction", "pop_loyalist_fraction"):
        return _compare(pop.get(key, 0), operator, value)
    if key == "owner":
        country = pop.get("owner", {})
        return all(_country_trigger(country, k, o, v) for k, o, v in _entries(value))
    if key == "owner.ig:ig_intelligentsia":
        return pop.get("managerial_intelligentsia", False)
    if key == "c:BIC":
        return pop.get("owner", {}).get("tag") == "BIC"
    if key == "pop_acceptance":
        return _compare(pop.get("acceptance", 100), operator, value)
    if key == "literacy_rate":
        return _compare(pop.get("literacy", 0), operator, value)
    if key == "culture" and isinstance(value, str):
        return False
    if key == "culture":
        return any(v == f"heritage_group_{pop.get('heritage', 'none')}" for _, _, v in _entries(value))
    if key == "scope:interest_group":
        (inner, _, wanted), = _entries(value)
        if inner == "law_stance":
            return pop.get("favors_minorities", False)
        if inner == "has_ideology":
            return False
        return pop.get("in_government", False) == (wanted == "yes")
    if key == "state":
        (inner, _, wanted), = _entries(value)
        if inner == "has_variable":
            return wanted in pop.get("state_vars", {})
        return pop.get("slave_state", False)
    raise AssertionError(f"unknown pop trigger {key}")


def _value(pop, token, values):
    try:
        return float(token)
    except ValueError:
        pass
    if token in ("standard_of_living", "this.standard_of_living"):
        return pop["sol"]
    if token in ("pop_radical_fraction", "pop_loyalist_fraction"):
        return pop.get(token, 0)
    if token == "literacy_rate":
        return pop.get("literacy", 0)
    if token == "pop_acceptance":
        return pop.get("acceptance", 100)
    if token.startswith("state.var:"):
        name = token[len("state.var:"):]
        if name not in pop.get("state_vars", {}):
            raise AssertionError(f"read of unset variable {name}")
        return pop["state_vars"][name]
    if token.startswith("owner.var:"):
        name = token[len("owner.var:"):]
        country_vars = pop.get("owner", {}).get("vars", {})
        if name not in country_vars:
            raise AssertionError(f"read of unset variable {name}")
        return country_vars[name]
    if token == "scope:interest_group.modifier:interest_group_in_government_attraction_mult":
        return pop.get("in_government_mult", 0)
    if token == "popularity":
        return pop.get("leader_popularity", 0)
    if token in values:
        return values[token]
    raise AssertionError(f"unknown value {token}")


def _run(pop, block, acc, values, lines):
    """Run `block`'s steps on `acc`; record each desc'd step in `lines`."""
    chain_done = False
    for key, operator, value in _entries(block):
        if key in ("desc", "limit"):
            continue
        if key in ("if", "else_if", "else"):
            if key == "if":
                chain_done = False
            if key != "if" and chain_done:
                continue
            limit = next((v for k, _, v in _entries(value) if k == "limit"), None)
            if key == "else" or limit is None or _all(pop, limit, _pop_trigger):
                chain_done = True
                acc = _run(pop, value, acc, values, lines)
            continue
        if key in ("scope:interest_group", "leader", "this"):  # LEADER_POPULARITY's scope change
            acc = _run(pop, value, acc, values, lines)
            continue
        if isinstance(value, (dict, list)):
            operand = _run(pop, value, 0.0, values, lines)
            desc = next((v.strip('"') for k, _, v in _entries(value) if k == "desc"), None)
            if desc:
                lines.append((desc, round(operand, 6)))
        else:
            operand = _value(pop, value, values)
        if key == "value":
            acc = operand
        elif key == "add":
            acc += operand
        elif key == "subtract":
            acc -= operand
        elif key == "multiply":
            acc *= operand
        elif key == "divide":
            acc /= operand
        elif key == "max":
            acc = min(acc, operand)
        elif key == "min":
            acc = max(acc, operand)
        else:
            raise AssertionError(f"unknown step {key}")
    return acc


def evaluate(pop_weight_lines, pop, values=None):
    """(weight, [(desc, value)]) of a pop_weight's stripped lines for `pop`."""
    parser = ParadoxFileParser()
    parsed, _ = parser.parse_object(parser.tokenize("{\n" + "\n".join(pop_weight_lines) + "\n}"))
    lines = []
    weight = _run(pop, parsed, 0.0, _script_values() if values is None else values, lines)
    return weight, lines


def _country(gap=None, shift=None, laws=(), edu=None, techs=()):
    variables = {}
    if gap is not None:
        variables[g.GAP] = gap
    if shift is not None:
        variables[g.SHIFT] = shift
    if edu is not None:
        variables[g.EDU] = edu
    return {"tag": "XXX", "laws": set(laws), "vars": variables, "techs": set(techs)}


def _pop(kind, sol, **extra):
    """A pop of a default-hierarchy profession at `sol`."""
    strata, group = {
        "clerks": ("lower", "bg_service"),
        "laborers": ("lower", "bg_manufacturing"),
        "machinists": ("lower", "bg_manufacturing"),
        "peasants": ("lower", "bg_agriculture"),
        "shopkeepers": ("middle", "bg_service"),
        "engineers": ("middle", "bg_manufacturing"),
        "bureaucrats": ("middle", "bg_government"),
        "farmers": ("middle", "bg_agriculture"),
        "academics": ("middle", "bg_service"),
    }[kind]
    pop = {"type": kind, "strata": strata, "group": group, "sol": sol, "owner": _country()}
    pop.update(extra)
    return pop


# ---------------------------------------------------------------------------
# The generator
# ---------------------------------------------------------------------------

# A vanilla-shaped Petty Bourgeoisie field: no value line, the four SoL terms,
# a level gate, a multiplier and a comment.
VANILLA_PB = """ig_petty_bourgeoisie = {
	pop_weight = {
		if = {
			limit = { strata = lower standard_of_living > 10 }
			add = { desc = "POP_BASE_ATTRACTION" value = standard_of_living multiply = 2 }
		}
		else_if = {
			limit = { pop_typically_counts_as_middle_strata = yes }
			add = { desc = "POP_BASE_ATTRACTION" value = standard_of_living multiply = 3 }
		}
		add = {
			desc = "POP_CLERKS"
			if = {
				limit = { is_pop_type = clerks }
				value = 75
				add = standard_of_living # a comment that stays
			}
		}
		if = {
			limit = { standard_of_living >= 10 }
			add = { desc = "URBAN_POP" value = standard_of_living multiply = 2 }
		}
		multiply = { desc = "POP_RADICALS" value = 1 }
	}
}
"""

VANILLA_TU = """ig_trade_unions = {
	pop_weight = {
		value = 0
		add = { desc = "POP_CLERKS" if = { limit = { is_pop_type = clerks } value = 35 subtract = standard_of_living } }
		multiply = { desc = "LEADER_POPULARITY" value = 1 }
	}
}
"""


class GeneratorTest(unittest.TestCase):
    def _restated(self, text):
        return g.restate(field_lines(text, "pop_weight"), g.interest_group_key(text))

    def test_pb_opens_with_a_value_line(self):
        self.assertEqual(self._restated(VANILLA_PB)[0], g.VALUE_LINE)
        self.assertNotIn(g.VALUE_LINE, self._restated(VANILLA_TU))

    def test_every_pb_sol_read_is_capped(self):
        lines = self._restated(VANILLA_PB)
        for i, line in enumerate(lines):
            if g._SOL_READ.match(line):
                with self.subTest(line=line):
                    self.assertTrue(line.startswith("value = standard_of_living"), line)
                    self.assertTrue(
                        lines[i + 1].startswith(f"max = {g.REF_LOWER}")
                        or lines[i + 1].startswith(f"max = {g.REF_MIDDLE}")
                        or lines[i + 1 : i + 8] == g._urban_cap_lines(),
                        lines[i + 1],
                    )

    def test_a_comment_on_a_wrapped_read_stays(self):
        self.assertIn("value = standard_of_living # a comment that stays", self._restated(VANILLA_PB))

    def test_an_uncapped_sol_read_raises(self):
        text = VANILLA_PB.replace('desc = "POP_CLERKS"', 'desc = "POP_SOMETHING_NEW"')
        with self.assertRaisesRegex(ValueError, "no cap rule"):
            self._restated(text)

    def test_unrestate_inverts_restate(self):
        for text in (VANILLA_PB, VANILLA_TU):
            key = g.interest_group_key(text)
            with self.subTest(key=key):
                self.assertEqual(g.unrestate(self._restated(text), key), field_lines(text, "pop_weight"))

    def test_unrestate_raises_on_an_altered_term(self):
        lines = self._restated(VANILLA_TU)
        lines[lines.index(f"multiply = {g.BUST_TU}")] = "multiply = 99"
        with self.assertRaisesRegex(ValueError, "missing or altered"):
            g.unrestate(lines, TU)

    def test_terms_go_ahead_of_the_multipliers(self):
        def at(lines, desc):
            return next(i for i, line in enumerate(lines) if f'desc = "{desc}"' in line)

        pb = self._restated(VANILLA_PB)
        self.assertLess(at(pb, g.DESC_BEHIND), at(pb, "POP_RADICALS"))
        self.assertGreater(at(pb, g.DESC_BEHIND), at(pb, "URBAN_POP"))
        tu = self._restated(VANILLA_TU)
        self.assertLess(at(tu, g.DESC_BEHIND), at(tu, "LEADER_POPULARITY"))

    def test_per_pop_terms_come_last(self):
        pb = self._restated(VANILLA_PB)
        self.assertEqual(pb[-len(g.pb_terms()[1]):], g.pb_terms()[1])
        tu = self._restated(VANILLA_TU)
        self.assertEqual(tu[-len(g.tu_terms()[1]):], g.tu_terms()[1])

    def test_build_inject_is_tab_formatted(self):
        for text in (VANILLA_PB, VANILLA_TU):
            block = g.build_inject(text) + "\n"
            self.assertEqual(format_text(block), block)


# ---------------------------------------------------------------------------
# The committed file
# ---------------------------------------------------------------------------


class CommittedFileTest(unittest.TestCase):
    """What CI can check of the committed file: it is what the generator writes
    from the lines it restates, and those lines match the committed snapshot
    (vanilla_parsed/common/interest_groups.json) in values, descs, lines
    dropped or added, and order within one key. The snapshot keeps no order
    across keys, so a step moved past a term of another key passes CI; only a
    comparison with the game files catches it (test_matches_the_game_files,
    which skips without them, or the generator's --check). The header's game
    version is held to the snapshot's, so a vanilla patch (which rebuilds the
    snapshot) fails here until the generator is rerun."""

    @classmethod
    def setUpClass(cls):
        with open(COMMITTED, "rb") as file:
            cls.raw = file.read()
        cls.text = cls.raw.decode("utf-8-sig")
        cls.groups = re.findall(r"^INJECT:(\w+) = \{", cls.text, flags=re.MULTILINE)

    def restated(self, key):
        return field_lines("\n".join(field_lines(self.text, f"INJECT:{key}")), "pop_weight")

    def vanilla(self, key):
        return g.unrestate(self.restated(key), key)

    def test_one_bom(self):
        self.assertTrue(self.raw.startswith(b"\xef\xbb\xbf"))
        self.assertFalse(self.raw[3:].startswith(b"\xef\xbb\xbf"))

    def test_every_group(self):
        self.assertEqual(self.groups, list(g.FILES.values()))

    def _version(self):
        match = re.search(r"^# Restated from vanilla (\S+)\.$", self.text, flags=re.MULTILINE)
        self.assertIsNotNone(match, "the header doesn't name the game version")
        return match.group(1)

    def test_header_version_matches_the_snapshot(self):
        with open(os.path.join(ROOT, "vanilla_parsed", "manifest.json"), encoding="utf-8") as file:
            snapshot = json.load(file)["game_version"]
        self.assertEqual(
            self._version(),
            snapshot,
            "zz_te_ig_attraction.txt was restated from another game version: "
            "run scripts/generators/gen_ig_attraction.py on a machine with the game.",
        )

    def test_matches_a_fresh_generation(self):
        """Take the mod's terms and caps out of each committed block, rebuild a
        file from what is left, and regenerate. This catches a hand edit to the
        mod's terms, their placement or the formatting, and a generator change
        without a rerun. A hand edit to a restated vanilla line is carried into
        the rebuilt file too, so it is test_restated_lines_are_vanillas' and
        test_matches_the_game_files' to catch."""
        with tempfile.TemporaryDirectory() as tmp:
            for filename, key in g.FILES.items():
                with open(os.path.join(tmp, filename), "w", encoding="utf-8-sig") as file:
                    file.write(f"{key} = {{\npop_weight = {{\n" + "\n".join(self.vanilla(key)) + "\n}\n}\n")
            self.assertEqual(
                g.build_file(tmp, self._version()),
                self.text,
                "zz_te_ig_attraction.txt is stale: run scripts/generators/gen_ig_attraction.py",
            )

    def test_restated_lines_are_vanillas(self):
        """Each block's vanilla lines (the committed block less the mod's terms
        and caps) parse to the snapshot's pop_weight. Both sides group a
        repeated key's entries, so this holds values, descs, dropped or added
        lines and the order within one key, not the order across keys."""
        with open(SNAPSHOT, encoding="utf-8") as file:
            snapshot = vanilla_parsed.decode(json.load(file))
        for key in self.groups:
            parser = ParadoxFileParser()
            text = f"{key} = {{\npop_weight = {{\n" + "\n".join(self.vanilla(key)) + "\n}\n}\n"
            parser.merge_data(parser.parse_object(parser.tokenize("{" + text + "}"))[0])
            with self.subTest(group=key):
                self.assertEqual(
                    _norm(parser.data[key][1]["pop_weight"]),
                    _norm(snapshot[key][1]["pop_weight"]),
                    "a restated vanilla line differs from vanilla_parsed/: rerun "
                    "scripts/generators/gen_ig_attraction.py, or undo a hand edit",
                )

    def test_matches_the_game_files(self):
        """A generation from the game's own files reproduces the committed file,
        cross-key order included, when the game is the header's version. Skips
        without the game (CI)."""
        try:
            directory = g.vanilla_interest_groups_dir()
        except RuntimeError:  # no game path configured on this machine
            directory = None
        if not directory or not os.path.isdir(directory):
            self.skipTest("no game files: the generator's --check covers this on a machine with the game")
        live = vanilla_parsed.live_game_version(g.path_constants.base_game_path)
        if live != self._version():
            self.skipTest(f"the game is {live}, the file was restated from {self._version()}")
        self.assertEqual(
            g.build_file(directory, live),
            self.text,
            "zz_te_ig_attraction.txt differs from a generation from the game files: "
            "run scripts/generators/gen_ig_attraction.py, or undo a hand edit",
        )

    def test_every_pb_sol_read_is_capped(self):
        """Every standard-of-living read in the Petty Bourgeoisie's restated
        field sits under a cap at its reference, apart from vanilla's level
        gates (comparisons, which _SOL_READ doesn't match)."""
        lines = self.restated(PB)
        reads = [i for i, line in enumerate(lines) if g._SOL_READ.match(line)]
        self.assertEqual(len(reads), 4)
        for i in reads:
            with self.subTest(line=i):
                self.assertTrue(
                    lines[i + 1] in (f"max = {g.REF_LOWER}", f"max = {g.REF_MIDDLE}")
                    or lines[i + 1 : i + 8] == g._urban_cap_lines()
                )

    def test_the_unions_sol_terms_are_vanillas(self):
        """The Trade Unions' falling SoL terms stay as vanilla's (§ 6.5): the
        restated field adds lines but changes none of vanilla's."""
        restated = self.restated(TU)
        self.assertNotIn(g.REF_LOWER, "\n".join(restated))
        self.assertNotIn(g.REF_MIDDLE, "\n".join(restated))
        self.assertEqual(
            [line for line in restated if "standard_of_living" in line],
            [line for line in self.vanilla(TU) if "standard_of_living" in line],
        )

    def test_the_devout_copy_is_vanillas_plus_one_branch(self):
        """00_devout.txt, without the marked branch, parses to the snapshot's Devout."""
        text = _read(os.path.join(ROOT, g.DEVOUT_RELPATH))
        self.assertIn(f"# Vanilla {self._version()}'s file", text)
        branch = "\n".join(g._free_churches_lines(3)) + "\n"
        self.assertEqual(text.count(branch), 1)
        parser = ParadoxFileParser()
        parser.merge_data(parser.parse_object(parser.tokenize("{" + text.replace(branch, "") + "}"))[0])
        with open(SNAPSHOT, encoding="utf-8") as file:
            snapshot = vanilla_parsed.decode(json.load(file))
        self.assertEqual(_norm(parser.data["ig_devout"][1]), _norm(snapshot["ig_devout"][1]))

    def test_the_devout_copy_matches_the_game_files(self):
        try:
            directory = g.vanilla_interest_groups_dir()
        except RuntimeError:
            directory = None
        if not directory or not os.path.isdir(directory):
            self.skipTest("no game files")
        live = vanilla_parsed.live_game_version(g.path_constants.base_game_path)
        if live != self._version():
            self.skipTest(f"the game is {live}")
        self.assertEqual(g.outputs(directory, live)[g.DEVOUT_RELPATH], _read(os.path.join(ROOT, g.DEVOUT_RELPATH)))

    def test_no_term_names_a_people(self):
        """The owner's rule (2026-12-31): no faith, culture, country or state by name."""
        for key in g.FILES.values():
            terms = "\n".join(line for term in g.group_terms(key) for line in term)
            self.assertNotRegex(terms, r"\b(c|cu|rel|s|region_state|sr):")
        self.assertNotRegex(_read(EFFECTS), r"\b(c|cu|rel|s|region_state|sr):[A-Za-z]")

    def test_variable_reads_are_guarded(self):
        """Each owner.var: read sits in an if whose limit checks the variable
        on the owner first (a released country has none until its first month)."""
        for key in self.groups:
            lines = self.restated(key)
            for i, line in enumerate(lines):
                for name in re.findall(r"owner\.var:(\w+)", line):
                    opener = max(j for j in range(i) if lines[j] == "if = {" and lines[j + 1] == "limit = {")
                    limit = lines[opener : i]
                    with self.subTest(group=key, line=line):
                        self.assertIn("owner = {", "\n".join(limit))
                        self.assertIn(f"has_variable = {name}", "\n".join(limit))

    def test_new_descs_have_loc(self):
        line = re.compile(r'^\s*([\w.]+):\d*\s*"(.*)"\s*$')
        loc = {}
        for name in os.listdir(LOC_DIR):
            if name.endswith(".yml"):
                for text in _read(os.path.join(LOC_DIR, name)).splitlines():
                    match = line.match(text)
                    if match:
                        loc[match.group(1)] = match.group(2)
        used = set(re.findall(r'desc = "(te_ig_attraction_\w+)"', self.text))
        self.assertEqual(used, set(g.NEW_DESCS))
        for desc in used:
            with self.subTest(desc=desc):
                self.assertTrue(loc.get(desc), f"{desc} has no loc")


class ValuesAndLawsTest(unittest.TestCase):
    def test_values_match_the_design(self):
        self.assertEqual(_script_values(), DESIGN_VALUES)

    def test_every_value_the_terms_read_is_defined(self):
        code = "\n".join(line.split("#", 1)[0] for line in _read(COMMITTED).splitlines())
        used = set(re.findall(r"\b(te_ig_attraction_\w+)\b", code)) - set(g.NEW_DESCS)
        self.assertEqual(used, set(DESIGN_VALUES) - {"te_ig_attraction_edu_half", "te_ig_attraction_clergy_full"})  # the census's

    def test_the_laws_carry_their_modifiers(self):
        parser = ParadoxFileParser()
        parser.parse_file(LAWS)
        for law, modifiers in DESIGN_LAWS.items():
            block = parser.data[law][1]["modifier"][1]
            for name, value in modifiers.items():
                with self.subTest(law=law, modifier=name):
                    self.assertAlmostEqual(float(block[name][1]), value)


# ---------------------------------------------------------------------------
# The arithmetic, through the evaluator
# ---------------------------------------------------------------------------


class ArithmeticTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        text = _read(COMMITTED)
        cls.restated = {}
        cls.vanilla = {}
        for key in (PB, TU, INT, DEV):
            lines = field_lines("\n".join(field_lines(text, f"INJECT:{key}")), "pop_weight")
            cls.restated[key] = lines
            cls.vanilla[key] = g.unrestate(lines, key)

    def weight(self, key, pop, vanilla=False):
        return evaluate((self.vanilla if vanilla else self.restated)[key], pop)

    def line(self, key, pop, desc):
        found = [value for d, value in self.weight(key, pop)[1] if d == desc]
        return found[0] if found else None

    def test_below_the_cap_is_vanilla(self):
        """With no gap, no radicals and no loyalists, a pop at or below its
        reference SoL weighs exactly what it does in vanilla (§ 6.1)."""
        pops = [
            _pop("clerks", 9.5),
            _pop("clerks", 10),
            _pop("laborers", 8),
            _pop("machinists", 10),
            _pop("peasants", 6),
            _pop("shopkeepers", 15),
            _pop("engineers", 20),
            _pop("academics", 12),
            _pop("bureaucrats", 18, owner=_country(laws={"law_elected_bureaucrats"})),
            _pop("bureaucrats", 18, managerial_intelligentsia=True),
            _pop("farmers", 12, owner=_country(laws={"law_peasant_proprietorship"})),
            _pop("shopkeepers", 15, in_government=True, leader_popularity=40),
        ]
        for pop in pops:
            for key in (PB, TU):
                with self.subTest(group=key, pop=pop["type"], sol=pop["sol"]):
                    self.assertAlmostEqual(self.weight(key, pop)[0], self.weight(key, pop, vanilla=True)[0])

    def test_a_clerk_at_sol_30(self):
        """Play-test item 2: the PB's Clerks line reads 85 and its urban line
        20 (vanilla: 105 and 60); the Unions' lines are vanilla's."""
        clerk = _pop("clerks", 30)
        self.assertEqual(self.line(PB, clerk, "POP_CLERKS"), 85)
        self.assertEqual(self.line(PB, clerk, "URBAN_POP"), 20)
        self.assertEqual(self.line(PB, clerk, "POP_BASE_ATTRACTION"), 20)
        self.assertEqual(self.weight(PB, clerk)[0], 125)
        self.assertEqual(self.weight(PB, clerk, vanilla=True)[0], 225)
        self.assertEqual(self.weight(TU, clerk), self.weight(TU, clerk, vanilla=True))

    def test_middle_strata_hold_at_the_middle_reference(self):
        shopkeeper = _pop("shopkeepers", 37)
        self.assertEqual(self.line(PB, shopkeeper, "POP_BASE_ATTRACTION"), 60)
        self.assertEqual(self.line(PB, shopkeeper, "URBAN_POP"), 40)

    def test_bust(self):
        """§ 6.2: A x min(-gap, shift, 15) to the PB for the middle strata,
        B x the same to the Unions for the lower."""
        cases = [(-8, 5, 50), (-8, 20, 80), (-20, 30, 150), (-3, 0.5, 5)]
        for gap, shift, expected in cases:
            country = _country(gap=gap, shift=shift)
            with self.subTest(gap=gap, shift=shift):
                self.assertAlmostEqual(self.line(PB, _pop("shopkeepers", 30, owner=country), g.DESC_BEHIND), expected)
                self.assertAlmostEqual(self.line(TU, _pop("laborers", 20, owner=country), g.DESC_BEHIND), expected)
                self.assertIsNone(self.line(PB, _pop("laborers", 20, owner=country), g.DESC_BEHIND))
                self.assertIsNone(self.line(TU, _pop("engineers", 20, owner=country), g.DESC_BEHIND))

    def test_no_bust_at_the_default_floor(self):
        """A shift of 0 (the default floor) gives no bust line at all."""
        country = _country(gap=-6, shift=0)
        self.assertIsNone(self.line(PB, _pop("shopkeepers", 15, owner=country), g.DESC_BEHIND))
        self.assertIsNone(self.line(TU, _pop("laborers", 8, owner=country), g.DESC_BEHIND))

    def test_a_country_with_no_variables_reads_nothing(self):
        """A country released this month has neither variable: no line, and no
        read of an unset variable (the evaluator raises on one)."""
        for key, kind, sol in ((PB, "shopkeepers", 15), (TU, "laborers", 9), (PB, "clerks", 9)):
            with self.subTest(group=key, pop=kind):
                pop = _pop(kind, sol, owner=_country())
                self.assertEqual(self.weight(key, pop), self.weight(key, pop, vanilla=True))

    def test_boom(self):
        """§ 6.2: C x min(gap, 10) to the PB for non-agricultural pops."""
        for gap, expected in ((4, 8), (15, 20)):
            country = _country(gap=gap, shift=12)
            with self.subTest(gap=gap):
                self.assertAlmostEqual(self.line(PB, _pop("clerks", 20, owner=country), g.DESC_AHEAD), expected)
                self.assertAlmostEqual(self.line(PB, _pop("shopkeepers", 20, owner=country), g.DESC_AHEAD), expected)
                self.assertIsNone(self.line(PB, _pop("farmers", 20, owner=country), g.DESC_AHEAD))
                self.assertIsNone(self.line(TU, _pop("laborers", 20, owner=country), g.DESC_AHEAD))

    def test_per_pop_terms(self):
        """§ 6.3: x (1 + 0.25 x fraction), middle radicals on the PB, lower
        radicals on the Unions, lower loyalists on the PB."""
        self.assertAlmostEqual(self.line(PB, _pop("shopkeepers", 15, pop_radical_fraction=0.4), g.DESC_RADICAL_MIDDLE), 1.1)
        self.assertAlmostEqual(self.line(PB, _pop("clerks", 15, pop_loyalist_fraction=1), g.DESC_CONTENT_WORKERS), 1.25)
        self.assertAlmostEqual(self.line(TU, _pop("laborers", 15, pop_radical_fraction=1), g.DESC_RADICAL_WORKERS), 1.25)
        self.assertIsNone(self.line(PB, _pop("clerks", 15, pop_radical_fraction=1), g.DESC_RADICAL_MIDDLE))
        self.assertIsNone(self.line(TU, _pop("laborers", 15, pop_loyalist_fraction=1), g.DESC_RADICAL_WORKERS))
        self.assertIsNone(self.line(PB, _pop("shopkeepers", 15), g.DESC_RADICAL_MIDDLE))

    def test_the_bust_is_scaled_by_vanillas_multipliers(self):
        """The bust goes ahead of vanilla's multipliers, so a governing group's
        loyalists scale it as they scale vanilla's terms."""
        country = _country(gap=-10, shift=10)
        plain = _pop("shopkeepers", 15, owner=country, in_government=True)
        loyal = _pop("shopkeepers", 15, owner=country, in_government=True, pop_loyalist_fraction=1)
        self.assertAlmostEqual(self.weight(PB, loyal)[0], self.weight(PB, plain)[0] * 1.25)

    def test_education_moves_professionals_and_workers_apart(self):
        """A half-educated state (skills of 4): +100 to the Intelligentsia for a clerk, +50 to the Petty Bourgeoisie for a
        laborer; a laborer in a better schooled state is less left behind."""
        country = _country(edu=0.5)
        clerk = _pop("clerks", 12, owner=country, state_vars={g.EDU: 0.5})
        self.assertAlmostEqual(self.line(INT, clerk, g.DESC_EDUCATED), 100)
        self.assertIsNone(self.line(PB, clerk, g.DESC_LEFT_BEHIND))
        for edu, expected in ((0.5, 50), (0.7, 30), (None, 100)):
            laborer = _pop("laborers", 12, owner=country, state_vars={} if edu is None else {g.EDU: edu})
            self.assertAlmostEqual(self.line(PB, laborer, g.DESC_LEFT_BEHIND), expected)
        self.assertIsNone(self.line(PB, _pop("shopkeepers", 12, owner=country), g.DESC_LEFT_BEHIND))

    def test_minority_status(self):
        """x (1 + 6 x literacy x shortfall), at most x4, for a group that approves, after Human Rights only."""
        after = _country(techs={"human_rights"})
        for acceptance, literacy, expected in ((80, 1, 2.2), (80, 0.5, 1.6), (40, 0.9, 4), (99, 1, 1.06)):
            pop = _pop("laborers", 9, owner=after, acceptance=acceptance, literacy=literacy, favors_minorities=True)
            for key in (TU, INT, DEV, PB):
                with self.subTest(group=key, acceptance=acceptance):
                    self.assertAlmostEqual(self.line(key, pop, g.DESC_MINORITY), expected)
        pop = _pop("laborers", 9, acceptance=40, literacy=0.9, favors_minorities=True)
        self.assertIsNone(self.line(TU, pop, g.DESC_MINORITY))  # no Human Rights yet
        pop = _pop("laborers", 9, owner=after, acceptance=40, literacy=0.9)
        self.assertIsNone(self.line(TU, pop, g.DESC_MINORITY))  # the group doesn't approve
        pop = _pop("laborers", 9, owner=after, literacy=0.9, favors_minorities=True)
        self.assertIsNone(self.line(TU, pop, g.DESC_MINORITY))  # fully accepted

    def test_clergy(self):
        """Three times the country's clergy: +50 for a literate pop, a third of that at a third of the literacy."""
        for ratio, literacy, expected in ((2, 1, 50), (2, 1 / 3, 50 / 3), (-0.5, 1, -12.5)):
            pop = _pop("clerks", 12, literacy=literacy, state_vars={g.CLERGY_VAR: ratio})
            self.assertAlmostEqual(self.line(DEV, pop, g.DESC_CLERGY), expected, places=4)

    def test_1836_is_vanilla(self):
        """Without the census's figures and Human Rights, the Intelligentsia and the Devout weigh what vanilla's do."""
        for kind in ("clerks", "laborers", "peasants", "academics", "bureaucrats"):
            pop = _pop(kind, 9, acceptance=30, literacy=0.6, favors_minorities=True)
            for key in (INT, DEV):
                self.assertEqual(self.weight(key, pop), self.weight(key, pop, vanilla=True))


class RefreshTest(unittest.TestCase):
    """What the census stores for the terms (te_ig_attraction_effects.txt)."""

    def test_the_census_refreshes_after_its_own_figures(self):
        text = _read(os.path.join(ROOT, "common", "scripted_effects", "te_demog_skills_effects.txt"))
        body = text[text.index("te_demog_sk_country = {"):]
        call = body.index("te_ig_attraction_refresh = yes")
        for needed in ("A = letters", "A = science"):
            self.assertLess(body.index(needed), call)

    def test_manor_house_clergy_do_not_count(self):
        text = _read(os.path.join(ROOT, "common", "scripted_effects", "te_demog_skills_effects.txt"))
        self.assertRegex(text, r"is_pop_type = clergymen\s+is_employed = yes\s+NOT = \{ pop_employment_building_group = bg_manor_houses \}")
        self.assertIn("name = te_dg_towncl value = local_var:te_sk_towncl", text)

    def test_a_game_without_a_census_drops_them(self):
        text = _read(os.path.join(ROOT, "common", "on_actions", "te_demog_on_actions.txt"))
        self.assertRegex(text, r"limit = \{ NOT = \{ te_demog_cohorts_run = yes \} \}\s+te_ig_attraction_clear = yes")

    def test_the_share(self):
        parser = ParadoxFileParser()
        parser.parse_file(VALUES)
        text = _read(VALUES)
        block = field_lines(text, "te_ig_attraction_edu_share")
        for skills, expected in (((0.8, 0.9), 0), ((1, 1), 0), ((4, 4), 0.5), ((3, 5), 0.5), ((10, 10), 0.75)):
            lines = ["value = 0", "add = {", *[re.sub(r"var:te_dg_sk_(\w+)", r"\1", line) for line in block], "}"]
            values = {**_script_values(), "letters": skills[0], "science": skills[1]}
            self.assertAlmostEqual(evaluate(lines, {}, values)[0], expected)


if __name__ == "__main__":
    unittest.main()
