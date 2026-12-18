"""Private Actors, concessions: the legal bases and closure (spec
docs/superpowers/specs/2026-11-28-private-actors-second-pass-design.md § 6.5, "Where one may open" and "Closed", and
§ 6.3's ceiling table; plan docs/superpowers/plans/2026-11-29-private-actors-concessions.md Task C1).

What is pinned here:

- the six bases, each a trigger in state scope that reads only the scopes the basis write saves (so the search, which
  saves no host, and the quarter read them alike), and the code their first match gives: the frontier 6, any other
  decentralized host 0, then a subject 1, an investment treaty 2, a power bloc 3, Corporate Concessions 4, the open
  world 5, else 0; only the write evaluates the code;
- the bloc basis reads Foreign Investment III to V (tiers replace the one below) and a host of lower rank; the
  Corporate Concessions basis names the firm, so two firms of one home in one state read it apart (Review Focus 3);
- closure: a trade policy closed to foreigners, private ownership ended, or an embargo either way, for a country
  (a decentralized nation's frontier stands on the home's own law, P4); of the six bases it takes the open world
  alone, and every opening;
- the basis is read every quarter, before the strength step and under no limit of its own (Review Focus 2), and a
  search tries a site only where one holds and the host is open; the opening records the basis it opens under;
- the ceiling's legal term: 20 for a subject, a treaty or a bloc, 10 for Corporate Concessions, 0 for the open world
  and the frontier;
- the basis rides the slot (FIELDS: the later tasks add theirs), and a lost basis writes its line once (P6) in both
  ledgers, with the notice to a player home (P5).

Run: .venv/bin/python -m pytest test_private_actors_basis.py -q
"""

import re
import sys
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts" / "generators"))

import gen_ai_probe  # noqa: E402

EFFECTS = "common/scripted_effects/te_pa_abroad_effects.txt"
TRIGGERS = "common/scripted_triggers/te_pa_abroad_triggers.txt"
VALUES = "common/script_values/te_pa_abroad_values.txt"
CUSTOM_LOC = "common/customizable_localization/te_pa_custom_loc.txt"
MESSAGES = "common/messages/te_pa_messages.txt"

# The six bases in the order the code reads them, and the code each gives.
BASES = {
    "te_pa_cn_b_frontier": "6",
    "te_pa_cn_b_subject": "1",
    "te_pa_cn_b_treaty": "2",
    "te_pa_cn_b_bloc": "3",
    "te_pa_cn_b_cc": "4",
    "te_pa_cn_b_open": "5",
}
# The fields a concession's slot carries that this track adds: each is loaded, saved, unloaded and dropped with the
# slot (C3 adds `pw` and `tw`). C2's `came`, what a concession came for, went once privilege was sized against upkeep
# and nothing read it (C8).
FIELDS = ["basis", "pw", "tw"]


def text(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def parse_text(source: str) -> dict:
    p = ParadoxFileParser()
    return p.parse_object(p.tokenize("{" + source + "}"))[0]


def parse(rel) -> dict:
    return parse_text(text(rel))


def te_pa(folder: str) -> dict:
    out = {}
    for path in sorted((ROOT / folder).glob("te_pa_*.txt")):
        out.update(parse(path.relative_to(ROOT)))
    return out


def items(node):
    for part in node if isinstance(node, list) else [node]:
        if isinstance(part, dict):
            for key, (op, value) in part.items():
                yield key, op, value


def walk(node):
    for key, op, value in items(node):
        yield key, op, value
        if isinstance(value, (dict, list)):
            yield from walk(value)


def mask(source: str) -> str:
    """Comments and strings blanked, the length kept, so braces in them are not counted."""
    return re.sub(r'"[^"\n]*"|#[^\n]*', lambda m: " " * len(m.group(0)), source)


def block(source: str, name: str) -> str:
    """The text of a top-level block, from its name to its closing brace."""
    masked = mask(source)
    m = re.search(r"^" + re.escape(name) + r"\s*=\s*\{", masked, re.M)
    assert m, name
    depth, i = 0, m.end() - 1
    while True:
        if masked[i] == "{":
            depth += 1
        elif masked[i] == "}":
            depth -= 1
            if depth == 0:
                return source[m.start():i + 1]
        i += 1


def depth_at(source: str, index: int) -> int:
    masked = mask(source[:index])
    return masked.count("{") - masked.count("}")


def callers(effects: dict, name: str) -> set:
    return {top for top, (_op, body) in effects.items() if any(k == name for k, _o, _v in walk(body))}


def readers(effects: dict, name: str) -> set:
    return {top for top, (_op, body) in effects.items() if any(v == name for _k, _o, v in walk(body))}


class Unset(Exception):
    """A variable read without a guard while it is unset: the engine logs it."""


def holds(limit, env: dict) -> bool:
    """A limit block's truth for the variables in env (absent: unset), for the forms these effects use: has_variable,
    var:X compared with a number (?= false when unset, any other comparison an error), NOT of one child, AND, OR. Read
    in order, stopping at the first false child, as the engine does."""
    for key, op, value in items(limit):
        if key == "has_variable":
            ok = value in env
        elif key.startswith("var:"):
            name = key[4:]
            if name not in env:
                if op != "?=":
                    raise Unset(name)
                ok = False
            else:
                have, want = env[name], float(value)
                ok = {"?=": have == want, "=": have == want, ">": have > want, ">=": have >= want,
                      "<": have < want, "<=": have <= want}[op]
        elif key == "NOT":
            assert len(list(items(value))) == 1, "a NOT of one child only"
            ok = not holds(value, env)
        elif key == "AND":
            ok = holds(value, env)
        elif key == "OR":
            ok = any(holds({k: (o, v)}, env) for k, o, v in items(value))
        else:
            raise AssertionError(f"unmodeled trigger {key}")
        if not ok:
            return False
    return True


def get(node, key):
    """The value of a block's first `key = …`."""
    return next(v for k, _o, v in items(node) if k == key)


def chain(body) -> list:
    """The if / else_if chain of a block, in order, each as (limit, its body)."""
    out = []
    for key, _op, value in items(body):
        if key == "if":
            out = [(get(value, "limit"), value)]
        elif key == "else_if":
            out.append((get(value, "limit"), value))
    return out


def taken(body, env: dict):
    """The body of the first branch of a block's if / else_if chain whose limit holds, else None."""
    for limit, branch in chain(body):
        if holds(limit, env):
            return branch
    return None


def basis_taken(effects: dict, env: dict):
    """The quarter's read of a slot's basis in te_pa_cn_slot_quarter (its line on a loss or a return): the body of the
    first branch of the if / else_if chain on te_pa_cn_basis_now whose limit holds, else None."""
    def find(node):
        found = []
        for key, _op, value in items(node):
            if key == "if" and "var:te_pa_cn_basis_now" in [k for k, _o, _v in items(get(value, "limit"))]:
                found = [(get(value, "limit"), value)]
            elif key == "else_if" and found:
                found.append((get(value, "limit"), value))
            elif found:
                return found
            elif isinstance(value, (dict, list)):
                inner = find(value)
                if inner:
                    return inner
        return found
    for limit, branch in find(effects["te_pa_cn_slot_quarter"][1]):
        if holds(limit, env):
            return branch
    return None


def value_of(name: str, values: dict, env: dict) -> float:
    """A script value of the forms these files use: value = N or a named number, and one if / else_if chain."""
    _op, body = values[name]
    if not isinstance(body, (dict, list)):
        return float(body)
    out = None
    for key, _op, v in items(body):
        if key == "value":
            out = float(v) if re.fullmatch(r"-?[\d.]+", v) else value_of(v, values, env)
    branch = taken(body, env)
    if branch is not None:
        v = get(branch, "value")
        out = float(v) if re.fullmatch(r"-?[\d.]+", v) else value_of(v, values, env)
    return out


class BasesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.triggers = text(TRIGGERS)
        cls.effects_text = text(EFFECTS)
        cls.values = parse(VALUES)

    def test_the_basis_code_reads_the_six_bases_in_order(self):
        _op, body = self.values["te_pa_cn_basis_code"]
        parts = list(items(body))
        self.assertEqual(parts[0], ("value", "=", "0"))
        self.assertEqual([k for k, _o, _v in parts[1:]], ["if"] + ["else_if"] * 6, "one chain")
        got = [(limit, get(branch, "value")) for limit, branch in chain(body)]
        decentralized = {"scope:te_pa_cn_bhost": ("=", {"is_country_type": ("=", "decentralized")})}
        names = list(BASES)
        expected = [({names[0]: ("=", "yes")}, "6"), (decentralized, "0")]
        expected += [({name: ("=", "yes")}, BASES[name]) for name in names[1:]]
        self.assertEqual(got, expected)
        # the first match wins: the frontier before the decentralized catch, which keeps a decentralized host from
        # any basis but the frontier (P3); the larger ceiling term and the real-investment rate before the rest
        for name in BASES:
            self.assertIn(f"{name} = {{", self.triggers)

    def test_the_bases_read_the_saved_scopes_only(self):
        for name in BASES:
            body = block(self.triggers, name)
            with self.subTest(basis=name):
                # never the quarter's scopes, which the search has not saved, nor the state's own owner link
                self.assertNotRegex(body, r"scope:te_pa_cn_(host|state)\b")
                self.assertNotRegex(body, r"\bowner\b")
                self.assertRegex(body, r"scope:te_pa_cn_bhost\b")
                self.assertRegex(body, r"scope:te_pa_home\b")
        self.assertIn("scope:te_pa_cn_bstate", block(self.triggers, "te_pa_cn_b_frontier"))
        self.assertIn("scope:te_pa_cn_firm", block(self.triggers, "te_pa_cn_b_cc"))

    def test_the_write_saves_the_scopes_and_alone_evaluates_the_code(self):
        write = block(self.effects_text, "te_pa_cn_basis_write")
        scopes = block(self.effects_text, "te_pa_cn_basis_scopes")
        self.assertIn("save_scope_as = te_pa_cn_bstate", scopes)
        self.assertIn("clear_saved_scope = te_pa_cn_bhost", scopes)
        self.assertIn("owner ?= { save_scope_as = te_pa_cn_bhost }", scopes)
        self.assertNotIn("set_variable", scopes, "saves only, so a tooltip walk runs it as a click does")
        self.assertRegex(write, r"te_pa_cn_basis_write = \{\s*te_pa_cn_basis_scopes = yes")
        self.assertRegex(write, r"limit = \{ exists = scope:te_pa_cn_bhost \}\s*"
                                r"set_variable = \{ name = te_pa_cn_basis_now value = te_pa_cn_basis_code \}")
        uses = []
        for folder in ("common/scripted_effects", "common/scripted_triggers", "common/script_values"):
            for path in sorted((ROOT / folder).glob("*.txt")):
                for m in re.finditer(r"\bte_pa_cn_basis_code\b", mask(path.read_text(encoding="utf-8-sig"))):
                    uses.append(path.name)
        # its definition and the write's one read
        self.assertEqual(sorted(uses), sorted(["te_pa_abroad_values.txt", "te_pa_abroad_effects.txt"]))
        self.assertEqual(readers(te_pa("common/scripted_effects"), "te_pa_cn_basis_code"), {"te_pa_cn_basis_write"})

    def test_any_basis_reads_as_the_code_above_0(self):
        """te_pa_cn_basis_any, the code's reading as a trigger (for a tooltip walk and a script value): the frontier,
        or a host that is no decentralized nation and any of the five others; the code's decentralized catch is its
        one 0 before them."""
        body = parse(TRIGGERS)["te_pa_cn_basis_any"][1]
        parts = [(k, v) for k, _o, v in items(body)]
        self.assertEqual(parts[0], ("exists", "scope:te_pa_cn_bhost"))
        either = get(body, "OR")
        self.assertEqual(get(either, "te_pa_cn_b_frontier"), "yes")
        rest = get(either, "AND")
        self.assertEqual(get(rest, "scope:te_pa_cn_bhost"), {"NOT": ("=", {"is_country_type": ("=", "decentralized")})})
        others = [k for k, _o, v in items(get(rest, "OR")) if v == "yes"]
        code_bases = [k for k, v in BASES.items() if k != "te_pa_cn_b_frontier"]
        self.assertEqual(others, code_bases, "the five others, as te_pa_cn_basis_code reads them")
        # the code: the frontier first, then the decentralized catch, then the five
        _op, code = self.values["te_pa_cn_basis_code"]
        firsts = [limit for limit, _b in chain(code)]
        self.assertEqual(firsts[0], {"te_pa_cn_b_frontier": ("=", "yes")})
        self.assertIn("scope:te_pa_cn_bhost", firsts[1])

    def test_the_subject_and_the_treaty(self):
        self.assertIn("scope:te_pa_cn_bhost = { is_subject_of = scope:te_pa_home }",
                      block(self.triggers, "te_pa_cn_b_subject"))
        # Basis 2 reads the host's own grant or, the third pass's R1, its top overlord's, through one helper that the
        # price's read shares, so the two agree.
        self.assertIn("te_pa_cn_rights_held = { HOST = scope:te_pa_cn_bhost HOME = scope:te_pa_home }",
                      block(self.triggers, "te_pa_cn_b_treaty"))
        held = block(self.triggers, "te_pa_cn_rights_held")
        self.assertIn("te_pa_cn_rights_own = { HOST = $HOST$ HOME = $HOME$ }", held)
        self.assertIn("te_pa_cn_rights_via_overlord = { HOST = $HOST$ HOME = $HOME$ }", held)
        own = block(self.triggers, "te_pa_cn_rights_own")
        for needed in ("$HOST$ = {", "any_scope_treaty = {", "any_scope_article = {",
                       "has_type = foreign_investment_rights", "source_country = $HOST$",
                       "target_country = $HOME$"):
            self.assertIn(needed, own)
        # the price's own read is the same helper
        self.assertIn("te_pa_cn_rights = yes", block(text(VALUES), "te_pa_cn_price_value"))
        self.assertIn("te_pa_cn_rights_held = { HOST = scope:te_pa_cn_host HOME = scope:te_pa_home }",
                      block(self.triggers, "te_pa_cn_rights"))

    def test_the_overlords_grant_is_basis_two(self):
        """R1: a subject host's top overlord's Investment Rights article, source that overlord and target the home,
        counts as the host's own; never where the overlord is the home (that is basis 1, a subject of the home)."""
        via = block(self.triggers, "te_pa_cn_rights_via_overlord")
        for needed in ("$HOST$ = {", "is_subject = yes", "top_overlord ?= {", "NOT = { this = $HOME$ }",
                       "any_scope_treaty = {", "has_type = foreign_investment_rights",
                       "source_country = $HOST$.top_overlord", "target_country = $HOME$"):
            self.assertIn(needed, via)
        # every reader of "the home holds rights in this host" goes through te_pa_cn_rights_held: the basis (and so
        # the code, its hover's row and the pledge's keep, te_pa_cn_basis_any), the price and Corporate Concessions'
        # gate
        self.assertIn("te_pa_cn_b_treaty = yes", block(self.triggers, "te_pa_cn_basis_any"))
        rights_triggers = text("common/scripted_triggers/te_pa_rights_triggers.txt")
        self.assertIn("te_pa_cn_b_treaty = yes", block(rights_triggers, "te_pa_cc_home_invests"))
        uses = re.findall(r"has_type = foreign_investment_rights", self.triggers)
        self.assertEqual(len(uses), 2, "only te_pa_cn_rights_own and te_pa_cn_rights_via_overlord read the article")

    def test_the_bloc_basis_reads_every_tier_and_rank(self):
        body = block(self.triggers, "te_pa_cn_b_bloc")
        self.assertIn("scope:te_pa_home.power_bloc ?= {", body)
        tiers = re.findall(r"has_principle = principle:principle_foreign_investment_(\d)", body)
        self.assertEqual(sorted(tiers), ["3", "4", "5"])
        self.assertRegex(body, r"OR = \{\s*(has_principle = principle:principle_foreign_investment_\d\s*){3}\}")
        self.assertIn("any_power_bloc_member = { this = scope:te_pa_cn_bhost }", body)
        self.assertIn("scope:te_pa_cn_bhost = { country_rank < scope:te_pa_home.country_rank }", body)
        # each tier the basis reads is a principle (tiers 4 and 5 are the mod's own)
        principles = text("common/power_bloc_principles/extra_power_bloc_principles.txt")
        for tier in tiers:
            self.assertRegex(principles, r"(?m)^(REPLACE:)?principle_foreign_investment_" + tier + r" = \{")

    def test_the_cc_basis_names_the_firm(self):
        # the article is read through te_pa_cn_cc_held (the host's own grant, or its top overlord's: the 2026-12-13
        # pledges design), with the slot's saved scopes
        body = block(self.triggers, "te_pa_cn_b_cc")
        self.assertIn("te_pa_cn_cc_held = { HOST = scope:te_pa_cn_bhost HOME = scope:te_pa_home "
                      "FIRM = scope:te_pa_cn_firm }", body)
        own = block(self.triggers, "te_pa_cn_cc_own")
        for needed in ("$HOST$ = {", "any_scope_treaty = {", "any_scope_article = {",
                       "has_type = corporate_concessions", "source_country = $HOST$",
                       "target_country = $HOME$", "input_company ?= $FIRM$"):
            self.assertIn(needed, own)
        article = text("common/treaty_articles/104_corporate_concessions.txt")
        self.assertRegex(article, r"(?m)^corporate_concessions = \{")
        self.assertRegex(article, r"required_inputs = \{\s*company\s*\}")
        # Review Focus 3: the basis is the slot's, read with the slot's own firm saved, so a second firm of the
        # same home in the same state does not read the first one's article
        quarter = block(self.effects_text, "te_pa_abroad_firm_quarter")
        self.assertLess(quarter.index("save_scope_as = te_pa_cn_firm"), quarter.index("te_pa_cn_slot_quarter"))
        self.assertRegex(quarter, r"limit = \{ te_pa_cn_slot_of = \{ N = 1 \} \}\s*"
                                  r"te_pa_cn_slot_quarter = \{ N = 1 M = 2 \}")

    def test_the_frontier_reads_the_homes_law_and_interest(self):
        body = block(self.triggers, "te_pa_cn_b_frontier")
        self.assertIn("scope:te_pa_cn_bhost = { is_country_type = decentralized }", body)
        self.assertIn("NOT = { has_law = law_type:law_no_colonial_affairs }", body)
        # te_pa_cn_ceiling_value's interest form, on the state the write saved
        self.assertRegex(body, r"any_scope_held_interest_marker = \{\s*region \?= \{ any_scope_state = "
                               r"\{ this = scope:te_pa_cn_bstate \} \}\s*\}")


class ClosedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.triggers = text(TRIGGERS)
        cls.effects = parse(EFFECTS)

    def test_closed_reads_trade_ownership_and_embargo(self):
        body = block(self.triggers, "te_pa_cn_host_closed")
        for needed in ("te_pa_cn_trade_closed = yes", "te_pa_private_ownership_ended = yes",
                       "has_diplomatic_pact = { who = $HOME$ type = embargo }"):
            self.assertIn(needed, body)
        # either direction: an embargo of the home by the host, or of the host by the home
        self.assertNotIn("is_initiator", body)
        # P4: closure is a country's; a decentralized nation's frontier stands on the home's own law
        self.assertIn("NOT = { is_country_type = decentralized }", body)
        trade = block(self.triggers, "te_pa_cn_trade_closed")
        for law in ("law_isolationism", "law_canton_system", "law_sakoku"):
            self.assertIn(f"has_law = law_type:{law}", trade)
        ownership = block(text("common/scripted_triggers/te_pa_core_triggers.txt"), "te_pa_private_ownership_ended")
        for law in ("law_command_economy", "law_cooperative_ownership"):
            self.assertIn(f"has_law = law_type:{law}", ownership)

    def test_closed_takes_only_the_open_world(self):
        for name in BASES:
            with self.subTest(basis=name):
                reads = "te_pa_cn_host_closed" in block(self.triggers, name)
                self.assertEqual(reads, name == "te_pa_cn_b_open")
        opened = block(self.triggers, "te_pa_cn_b_open")
        self.assertIn("scope:te_pa_home = { has_technology_researched = globalization }", opened)
        self.assertIn("scope:te_pa_cn_bhost = { NOT = { te_pa_cn_host_closed = { HOME = scope:te_pa_home } } }",
                      opened)
        self.assertRegex(text("common/technology/technologies/era_9.txt"), r"(?m)^globalization = \{")
        # the search asks it of every opening, whatever the basis
        _limit, branch = try_branch(self.effects)
        limit = get(branch, "limit")
        self.assertEqual(limit.get("owner"),
                         ("=", {"NOT": ("=", {"te_pa_cn_host_closed": ("=", {"HOME": ("=", "scope:te_pa_home")})})}))


def try_branch(effects: dict):
    """The one branch of te_pa_cn_site_weigh that tries a site, keeping the best by its order: (its limit, its body)."""
    _op, body = effects["te_pa_cn_site_weigh"]
    found = [(limit, branch) for limit, branch in chain(body)
             if any(v == "te_pa_cn_site_order" for k, _o, v in walk(branch))]
    assert len(found) == 1, found
    return found[0]


class SearchAndQuarterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = text(EFFECTS)
        cls.effects = parse(EFFECTS)
        cls.all_effects = te_pa("common/scripted_effects")

    def test_no_site_without_a_basis(self):
        search = block(self.text, "te_pa_cn_search_sites")
        # every walk weighs its candidates (the home's two, and C2's of the firm's own regional headquarters); none
        # is tried directly
        self.assertNotIn("te_pa_cn_site_order", search)
        self.assertEqual(search.count("te_pa_cn_site_weigh = yes"), 3)
        self.assertEqual(callers(self.all_effects, "te_pa_cn_site_weigh"), {"te_pa_cn_search_sites"})
        weigh = block(self.text, "te_pa_cn_site_weigh")
        write = weigh.index("te_pa_cn_basis_write = yes")
        tried = weigh.index("set_variable = { name = te_pa_cn_try value = te_pa_cn_site_order }")
        self.assertLess(write, tried)
        self.assertLess(tried, weigh.index("remove_variable = te_pa_cn_basis_now"))
        limit, _branch = try_branch(self.effects)
        self.assertEqual(limit.get("var:te_pa_cn_basis_now"), (">", "0"))
        # no candidate without a basis is tried: the branch's limit is false for a code of 0, whatever the host
        self.assertFalse(holds({"var:te_pa_cn_basis_now": (">", "0")}, {"te_pa_cn_basis_now": 0}))

    def test_the_opening_records_its_basis(self):
        opened = block(self.text, "te_pa_cn_open")
        self.assertLess(opened.index("te_pa_cn_basis_write = yes"), opened.index("te_pa_cn_write_new = { N = 1 }"))
        self.assertIn("remove_variable = te_pa_cn_basis_now", opened)
        self.assertLess(opened.index("te_pa_cn_write_new = { N = 2 }"),
                        opened.index("remove_variable = te_pa_cn_basis_now"))
        new = block(self.text, "te_pa_cn_write_new")
        self.assertLess(new.index("te_pa_cn_slot_drop = { N = $N$ }"),
                        new.index("name = te_pa_c$N$_basis value = var:te_pa_cn_basis_now"))

    def test_the_basis_is_read_every_quarter_before_the_strength_step(self):
        slot = block(self.text, "te_pa_cn_slot_quarter")
        read = slot.index("te_pa_cn_basis_write = yes")
        step = slot.index("te_pa_cn_strength_step = { N = $N$ }")
        self.assertLess(slot.index("set_variable = { name = te_pa_cn_w_kind value = 2 }"), read)
        self.assertLess(read, step)
        # Review Focus 2: under no limit of its own, in the block the step is in, so no quarter keeps the opening's
        # basis (or the last quarter's) past itself
        depth = depth_at(slot, read)
        self.assertEqual(depth_at(slot, step), depth)
        self.assertTrue(all(depth_at(slot, i) >= depth for i in range(read, step)))
        body = block(self.text, "te_pa_cn_slot_quarter")
        copied = body.index("set_variable = { name = te_pa_cn_w_basis value = var:te_pa_cn_basis_now }")
        self.assertLess(body.index("te_pa_cn_basis_write = yes"), copied)
        self.assertLess(copied, body.index("remove_variable = te_pa_cn_basis_now"))

    def test_every_slot_field_rides_the_slot(self):
        load = block(self.text, "te_pa_cn_load")
        save = block(self.text, "te_pa_cn_save")
        unload = block(self.text, "te_pa_cn_unload")
        drop = block(self.text, "te_pa_cn_slot_drop")
        for field in FIELDS:
            with self.subTest(field=field):
                self.assertIn(f"te_pa_cn_w_copy = {{ FROM = te_pa_c$N$_{field} TO = te_pa_cn_w_{field} }}", load)
                self.assertIn(f"te_pa_cn_w_copy = {{ FROM = te_pa_cn_w_{field} TO = te_pa_c$N$_{field} }}", save)
                self.assertIn(f"te_pa_drop = {{ VAR = te_pa_cn_w_{field} }}", unload)
                self.assertIn(f"te_pa_drop = {{ VAR = te_pa_c$N$_{field} }}", drop)
        # the copy drops what is unset, so a field a first-version slot never had stays unset in the work variables
        copy = block(self.text, "te_pa_cn_w_copy")
        self.assertIn("limit = { has_variable = $FROM$ }", copy)
        self.assertRegex(copy, r"else = \{\s*te_pa_drop = \{ VAR = \$TO\$ \}")
        # the header lists each field
        header = self.text[:self.text.index("te_pa_do_open_concession = {")]
        for field in FIELDS:
            self.assertIn(f"te_pa_c<N>_{field}", header)


class CeilingTest(unittest.TestCase):
    def test_the_ceiling_reads_the_legal_term(self):
        values = parse(VALUES)
        self.assertEqual(values["te_pa_ceiling_cn_legal_rights"][1], "20")
        self.assertEqual(values["te_pa_ceiling_cn_legal_cc"][1], "10")
        self.assertEqual(values["te_pa_ceiling_cn_legal_open"][1], "0")
        expected = {None: 0, 0: 0, 1: 20, 2: 20, 3: 20, 4: 10, 5: 0, 6: 0}
        for code, term in expected.items():
            with self.subTest(code=code):
                env = {} if code is None else {"te_pa_cn_w_basis": code}
                self.assertEqual(value_of("te_pa_cn_legal_value", values, env), term)
        # U3: the ceiling is its terms' sum (test_private_actors_ceiling_terms.py), the legal basis one of them
        self.assertIn("value = te_pa_ct_cn_raw", block(text(VALUES), "te_pa_cn_ceiling_value"))
        self.assertIn("add = te_pa_ct_cn_legal_value", block(text(VALUES), "te_pa_ct_cn_raw"))
        self.assertIn("value = te_pa_cn_legal_value", block(text(VALUES), "te_pa_ct_cn_legal_value"))
        # the first track's placeholder is gone everywhere
        for folder in ("common/script_values", "common/scripted_effects", "common/scripted_triggers", "gui"):
            for path in sorted((ROOT / folder).glob("*.*")):
                with self.subTest(file=path.name):
                    self.assertNotRegex(path.read_text(encoding="utf-8-sig"), r"\bte_pa_ceiling_cn_legal\b")


class LostBasisTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = text(EFFECTS)
        cls.effects = parse(EFFECTS)

    def lines(self, before, now) -> list:
        env = {"te_pa_cn_basis_now": now}
        if before is not None:
            env["te_pa_cn_w_basis"] = before
        branch = basis_taken(self.effects, env)
        if branch is None:
            return []
        return sorted(int(get(v, "VERB")) for k, _o, v in walk(branch) if k == "te_pa_cn_log_both")

    def test_a_lost_basis_writes_its_line_once(self):
        # P6: unset to 0 (a first-version slot with no basis) and a basis to none write 160; none to a basis 161;
        # nothing else writes a line, a change from one basis to another included
        for before in (None, 0, 1, 2, 3, 4, 5, 6):
            for now in (0, 1, 2, 3, 4, 5, 6):
                with self.subTest(before=before, now=now):
                    if now == 0:
                        want = [] if before == 0 else [160]
                    else:
                        want = [161] if before == 0 else []
                    self.assertEqual(self.lines(before, now), want)
        # each line is written there and nowhere else, to both ledgers as an opening's line 120 is
        for verb in (160, 161):
            found = []
            for path in sorted((ROOT / "common").rglob("te_pa_*.txt")):
                found += [path.name] * len(re.findall(rf"\bVERB = {verb}\b", path.read_text(encoding="utf-8-sig")))
            self.assertEqual(found, ["te_pa_abroad_effects.txt"], verb)
            self.assertIn(f"te_pa_cn_log_both = {{ N = $N$ VERB = {verb} KNOWN = 1 }}",
                          block(self.text, "te_pa_cn_slot_quarter"))
        # an opening's line is te_pa_cn_open_log's: 120, or 122 for a holding kept at a colony's release
        self.assertIn("te_pa_cn_open_log = { N = 1 }", block(self.text, "te_pa_cn_open"))
        self.assertIn("te_pa_cn_log_both = { N = $N$ VERB = 120 KNOWN = 1 }", block(self.text, "te_pa_cn_open_log"))

    def test_the_home_is_told_of_a_loss(self):
        # P5: the notice on a loss alone, to a player home, never for a slot kept quietly (its home believes it closed)
        lost = basis_taken(self.effects, {"te_pa_cn_basis_now": 0, "te_pa_cn_w_basis": 2})
        regained = basis_taken(self.effects, {"te_pa_cn_basis_now": 2, "te_pa_cn_w_basis": 0})
        notices = [v for k, _o, v in walk(lost) if k == "post_notification"]
        self.assertEqual(notices, ["te_pa_cn_basis_lost"])
        self.assertFalse([v for k, _o, v in walk(regained) if k == "post_notification"])
        body = block(self.text, "te_pa_cn_slot_quarter")
        notice = body[:body.index("post_notification = te_pa_cn_basis_lost")]
        for needed in ("NOT = { te_pa_cn_is_quiet = { N = $N$ } }", "scope:te_pa_home = { is_ai = no }",
                       "scope:te_pa_cn_firm = { save_scope_as = te_pa_note_firm }",
                       "save_scope_as = te_pa_note_state"):
            self.assertIn(needed, notice)
        self.assertRegex(text(MESSAGES), r"(?m)^te_pa_cn_basis_lost = \{\s*type = country")
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization" / "english").glob("*.yml"))
        for suffix in ("name", "desc", "tooltip"):
            self.assertRegex(loc, rf"(?m)^ notification_te_pa_cn_basis_lost_{suffix}:0 \"")

    def test_the_lines_have_their_text_and_tier(self):
        custom = text(CUSTOM_LOC)
        loc = "".join(p.read_text(encoding="utf-8-sig") for p in (ROOT / "localization" / "english").glob("*.yml"))
        for verb in (160, 161):
            with self.subTest(verb=verb):
                self.assertRegex(custom, rf"trigger = \{{ var:te_pa_l_verb \?= {verb} \}}\s*"
                                         rf"localization_key = te_pa_ledger_verb_{verb}\b")
                self.assertRegex(loc, rf"(?m)^ te_pa_ledger_verb_{verb}:0 \".*te_pa_l_target")
        self.assertEqual(gen_ai_probe.PA_LEDGER[160], ("outcome", "loses the legal basis for its concession"))
        self.assertEqual(gen_ai_probe.PA_LEDGER[161], ("outcome", "regains a legal basis for its concession"))



class WhatTheBasisLicensedTest(unittest.TestCase):
    """What the basis licensed goes with it (plan P8, the coordinator's call of 2026-11-29): a concession with no basis
    this quarter adds no Involvement and its trading post speeds no colony, as it already draws nothing and is paid
    nothing. Both read the quarter's own basis (te_pa_cn_w_basis, read before them), never the slot's saved one."""

    @classmethod
    def setUpClass(cls):
        cls.text = text(EFFECTS)
        cls.effects = parse(EFFECTS)

    def test_no_involvement_without_a_basis(self):
        involve = self.effects["te_pa_cn_involve"][1]
        limit = get(get(involve, "if"), "limit")
        for env, want in (({"te_pa_cn_w_add": 50, "te_pa_cn_w_basis": 2}, True),
                          ({"te_pa_cn_w_add": 50, "te_pa_cn_w_basis": 0}, False),
                          ({"te_pa_cn_w_add": 50}, False),
                          ({"te_pa_cn_w_add": 0, "te_pa_cn_w_basis": 2}, False)):
            with self.subTest(env=env):
                quiet_off = {k: v for k, v in env.items()}
                self.assertEqual(holds([{k: (o, v)} for k, o, v in items(limit) if k != "NOT"], quiet_off), want)
        self.assertIn("NOT = { te_pa_cn_is_quiet = { N = $N$ } }", block(self.text, "te_pa_cn_involve"))
        quarter = block(self.text, "te_pa_cn_slot_quarter")
        self.assertLess(quarter.index("te_pa_cn_basis_write = yes"), quarter.index("te_pa_cn_involve = { N = $N$ }"))

    def test_no_trading_post_without_a_basis(self):
        quarter = block(self.text, "te_pa_cn_slot_quarter")
        call = quarter.index("te_pa_cn_post_write = { N = $N$ }")
        guard = quarter[quarter.rindex("limit = {", 0, call):call]
        for needed in ("var:te_pa_cn_w_kind ?= 2", "NOT = { te_pa_cn_is_quiet = { N = $N$ } }",
                       "has_variable = te_pa_cn_w_basis", "var:te_pa_cn_w_basis > 0"):
            self.assertIn(needed, guard)
        self.assertEqual(quarter.count("te_pa_cn_post_write = { N = $N$ }"), 1)

    def test_a_quiet_row_says_nothing_of_its_basis(self):
        # P24: a quiet concession's row (its host's Abroad section, the state card) names no basis, so its status
        # 3, "No Basis", reads as sound instead
        fill = block(self.text, "te_pa_ab_row_fill")
        quiet = fill[fill.index("limit = { var:te_pa_ab_quiet ?= 1 }"):]
        quiet = quiet[:quiet.index("set_variable = { name = te_pa_ab_host")]
        self.assertIn("set_variable = { name = te_pa_ab_basis value = -1 }", quiet)
        self.assertRegex(quiet, r"limit = \{ var:te_pa_ab_st \?= 3 \}\s*set_variable = \{ name = te_pa_ab_st value = 0 \}")
        self.assertLess(fill.index("FROM = st TO = te_pa_ab_st"), fill.index("limit = { var:te_pa_ab_quiet ?= 1 }"))


if __name__ == "__main__":
    unittest.main()
