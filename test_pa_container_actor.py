"""Private Actors Phase 1: the container host (docs/superpowers/plans/2026-12-09-pa-container-host.md; spec
docs/superpowers/specs/2026-12-09-pa-subnational-criminal-corruption-design.md § 2.2, § 6 item 2).

A container actor's record lives on a script container (tag te_pa_ca, parent its country), te_pa_kind 3. What is pinned:

- nothing on main: the debug switch is 0 and the debug type is the only one hosted, so no country makes one; every walk
  of the country's list sits behind has_variable_list, so a country with none runs as before;
- the kind: te_pa_is_ca reads kind 3;
- the container rules (scripting_best_practices.md § "Per-Entity State: Script Containers"): every walk of te_pa_cas
  filters by the tag (a container culled with a dead parent leaves a dead entry); no actor ends inside a walk of the
  list it is on (a temporary list first); an actor leaves the list before its container is destroyed; no timed
  variable (a timed variable never expires on a container);
- a container has no owner link: its own code reads parent or scope:te_pa_home, never owner;
- the identity bar (spec § 2.3): the host reads no culture or religion;
- the wiring: the host's steps are called once each from the chassis's monthly, quarterly, rows, teardown, resume and
  revolution steps, at the places the plan gives; the rule off destroys rows and keeps records; the resume moves the
  actors' month stamps; a revolution's winner takes the loser's actors by set_parent and ends its own;
- the ledger: codes 700-719 the host's, written only in te_pa_ca_effects.txt, 720-999 kept for Phase 2 and 3; an entry
  by a container actor carries kind 3 and its type;
- the debug actor's income is a movement's dues at a tenth's support.

Run: .venv/bin/python -m pytest test_pa_container_actor.py -q
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CA_EFFECTS = "common/scripted_effects/te_pa_ca_effects.txt"
CA_VALUES = "common/script_values/te_pa_ca_values.txt"
CA_TRIGGERS = "common/scripted_triggers/te_pa_ca_triggers.txt"
CORE_EFFECTS = "common/scripted_effects/te_pa_core_effects.txt"
CORE_TRIGGERS = "common/scripted_triggers/te_pa_core_triggers.txt"
LEDGER_EFFECTS = "common/scripted_effects/te_pa_ledger_effects.txt"
MA_VALUES = "common/script_values/te_pa_ma_values.txt"
CA_FILES = (CA_EFFECTS, CA_VALUES, CA_TRIGGERS)


def read(rel) -> str:
    return (ROOT / rel).read_text(encoding="utf-8-sig")


def code(text: str) -> str:
    """The text with comments blanked (no quoted strings hold a # in these files)."""
    return "\n".join(line.split("#", 1)[0] for line in text.splitlines())


def close(text: str, open_at: int) -> int:
    """The index of the brace closing the one at open_at."""
    depth, i = 0, open_at
    while True:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return i
        i += 1


def blocks(text: str) -> dict:
    """{name: body} of each top-level `name = { ... }` block, comments blanked."""
    text = code(text)
    out = {}
    for m in re.finditer(r"^(\w+) = \{", text, re.M):
        out[m.group(1)] = text[m.end():close(text, m.end() - 1)]
    return out


def inner(body: str, at: int) -> str:
    """The inside of the block whose opening brace is the first at or after `at`."""
    i = body.index("{", at)
    return body[i + 1:close(body, i)]


def own_level(body: str) -> str:
    """body with every nested block's inside removed: the keys at its own level."""
    out, depth = [], 0
    for ch in body:
        if ch == "{":
            depth += 1
            if depth == 1:
                out.append("{")
            continue
        if ch == "}":
            depth -= 1
            if depth == 0:
                out.append("}")
            continue
        if depth == 0:
            out.append(ch)
    return "".join(out)


def script_files():
    for folder in ("common", "events"):
        for path in sorted((ROOT / folder).rglob("*.txt")):
            yield path


def list_walks(text: str, name: str, key: str = "variable"):
    """Each (iterator, body) of a walk over the list `name` (`variable = name`, or `list = name` for key 'list')."""
    for m in re.finditer(r"\b(every|any|random|ordered)_in_list = \{", text):
        body = inner(text, m.end() - 1)
        if re.search(rf"\b{key} = {name}\b", own_level(body)):
            yield m.group(1), body


class NothingOnMainTest(unittest.TestCase):
    def test_the_debug_switch_is_0(self):
        self.assertRegex(code(read(CA_VALUES)), r"(?m)^te_pa_ca_debug_on = 0\s*$")

    def test_only_the_debug_type_is_hosted_and_only_under_the_switch(self):
        hosted = blocks(read(CA_TRIGGERS))["te_pa_ca_hosted"]
        self.assertEqual(re.findall(r"var:te_pa_ca_type \?= (\d+)", hosted), ["1"])
        self.assertIn("te_pa_ca_debug_on > 0", hosted)

    def test_an_actor_is_made_only_where_one_may_be(self):
        """Every call of te_pa_ca_make sits in a block whose limit holds te_pa_ca_may_make (no uprising's while its war
        runs) and, for the debug type, the switch."""
        calls = 0
        for path in script_files():
            text = code(path.read_text(encoding="utf-8-sig", errors="replace"))
            for m in re.finditer(r"\bte_pa_ca_make = \{ TYPE = (\d+) \}", text):
                calls += 1
                before = text[:m.start()]
                limit_at = before.rfind("limit = {")
                limit = inner(text, limit_at)
                self.assertIn("te_pa_ca_may_make = yes", limit, path.name)
                if m.group(1) == "1":
                    self.assertIn("te_pa_ca_debug_on > 0", limit)
        self.assertEqual(calls, 1, "Phase 1 makes only the debug actor, from te_pa_ca_monthly")
        self.assertIn("NOT = { has_variable = te_cw_origin }", blocks(read(CA_TRIGGERS))["te_pa_ca_may_make"])

    def test_every_walk_of_the_list_is_behind_the_list(self):
        """A country with no container actor makes no list and runs none of the host's walks (Review Focus 1)."""
        for path in script_files():
            text = code(path.read_text(encoding="utf-8-sig", errors="replace"))
            for m in re.finditer(r"\b(?:every|any|random|ordered)_in_list = \{\s*variable = te_pa_cas\b", text):
                with self.subTest(file=path.name, at=m.start()):
                    before = text[max(0, m.start() - 400):m.start()]
                    self.assertIn("has_variable_list = te_pa_cas", before)


class KindTest(unittest.TestCase):
    def test_the_kind_is_3(self):
        self.assertEqual(blocks(read(CORE_TRIGGERS))["te_pa_is_ca"].split(), ["var:te_pa_kind", "?=", "3"])

    def test_a_new_record_is_kind_3_of_its_type(self):
        make = blocks(read(CA_EFFECTS))["te_pa_ca_make"]
        self.assertIn("set_variable = { name = te_pa_kind value = 3 }", make)
        self.assertIn("set_variable = { name = te_pa_ca_type value = $TYPE$ }", make)
        self.assertIn("tags = { te_pa_ca }", make)
        self.assertIn("parent = scope:te_pa_ca_home", make)
        self.assertIn("add_to_variable_list = { name = te_pa_cas target = scope:te_pa_ca_new }", make)


class ContainerRulesTest(unittest.TestCase):
    def test_every_walk_of_the_actors_filters_by_the_tag(self):
        found = 0
        for path in script_files():
            text = code(path.read_text(encoding="utf-8-sig", errors="replace"))
            for it, body in list_walks(text, "te_pa_cas"):
                found += 1
                with self.subTest(file=path.name, iterator=it):
                    if it == "any":
                        self.assertRegex(own_level(body) + body, r"has_tag = te_pa_ca\b")
                    else:
                        limit = inner(body, body.index("limit = {"))
                        self.assertIn("has_tag = te_pa_ca", limit)
        self.assertGreaterEqual(found, 8)

    def test_no_actor_ends_inside_a_walk_of_its_list(self):
        """te_pa_ca_end takes the actor off te_pa_cas: its callers walk a temporary list."""
        effects = blocks(read(CA_EFFECTS))
        callers = [name for name, body in effects.items() if "te_pa_ca_end = yes" in body]
        self.assertEqual(sorted(callers), ["te_pa_ca_monthly"])
        for name in callers:
            body = effects[name]
            for it, walk in list_walks(body, "te_pa_cas"):
                self.assertNotIn("te_pa_ca_end", walk, name)
            ends_in_temp = [w for t in ("te_pa_ca_unhosted",) for _i, w in list_walks(body, t, "list")
                            if "te_pa_ca_end = yes" in w]
            self.assertEqual(len(ends_in_temp), body.count("te_pa_ca_end = yes"), name)

    def test_the_row_leaves_out_the_grants_card(self):
        """te_pa_gen_pv_row_copy reads a grant's values only on an actor of its kind (#2499), and those values read owner
        and a movement's support (the independent review): the container's row copy leaves it out until a type can hold
        one."""
        self.assertNotIn("te_pa_gen_pv_row_copy", blocks(read(CA_EFFECTS))["te_pa_ca_row_copy"])

    def test_the_end_takes_its_country_from_its_parent(self):
        end = blocks(read(CA_EFFECTS))["te_pa_ca_end"]
        self.assertEqual(lines_of(end)[:2], ["save_scope_as = te_pa_ca_gone", "parent ?= { save_scope_as = te_pa_home }"])

    def test_an_actor_leaves_the_list_before_its_container_goes(self):
        end = blocks(read(CA_EFFECTS))["te_pa_ca_end"]
        leave = end.index("remove_list_variable = { name = te_pa_cas target = scope:te_pa_ca_gone }")
        self.assertLess(leave, end.rindex("destroy_container = yes"))
        self.assertEqual(lines_of(end)[-1], "destroy_container = yes")
        # its row: off the country's list, then destroyed
        row = end.index("remove_list_variable = { name = te_pa_ca_rows target = scope:te_pa_row_dead }")
        self.assertLess(row, end.index("destroy_container = yes"))

    def test_no_timed_variable(self):
        for rel in CA_FILES:
            self.assertNotRegex(code(read(rel)), r"\b(days|months|years) =", rel)

    def test_the_list_is_rebuilt_without_dead_entries(self):
        prune = blocks(read(CA_EFFECTS))["te_pa_ca_prune"]
        self.assertIn("NOT = { has_tag = te_pa_ca }", prune)
        self.assertIn("clear_variable_list = te_pa_cas", prune)
        self.assertLess(prune.index("te_pa_cas_keep"), prune.index("clear_variable_list = te_pa_cas"))
        monthly = blocks(read(CA_EFFECTS))["te_pa_ca_monthly"]
        self.assertEqual(lines_of(monthly)[0], "te_pa_ca_prune = yes")


class NoOwnerTest(unittest.TestCase):
    def test_the_hosts_code_reads_no_owner(self):
        for rel in CA_FILES:
            self.assertNotRegex(code(read(rel)), r"\bowner\b", rel)

    def test_the_row_takes_its_country_from_the_parent(self):
        make = blocks(read(CORE_EFFECTS))["te_pa_row_make"]
        self.assertRegex(make, r"if = \{\s*limit = \{ te_pa_is_ca = yes \}\s*clear_saved_scope = te_pa_row_home\s*"
                               r"parent \?= \{ save_scope_as = te_pa_row_home \}\s*\}\s*else = \{\s*"
                               r"owner = \{ save_scope_as = te_pa_row_home \}")


class IdentityBarTest(unittest.TestCase):
    def test_the_host_reads_no_culture_or_religion(self):
        for rel in CA_FILES:
            self.assertNotRegex(code(read(rel)).lower(), r"cultur|relig|faith", rel)


def lines_of(body: str) -> list:
    return [ln.strip() for ln in body.splitlines() if ln.strip()]


class WiringTest(unittest.TestCase):
    STEPS = {
        "te_pa_ca_monthly": "te_pa_monthly", "te_pa_ca_quarter": "te_pa_quarter",
        "te_pa_ca_rows_check": "te_pa_rows_check", "te_pa_ca_rows_sweep": "te_pa_rows_sweep",
        "te_pa_ca_teardown": "te_pa_teardown", "te_pa_ca_resume": "te_pa_resume",
        "te_pa_ca_cw_take": "te_pa_repair_after_civil_war",
    }

    @classmethod
    def setUpClass(cls):
        cls.core = blocks(read(CORE_EFFECTS))

    def test_each_step_is_called_once_from_its_chassis_step(self):
        for step, caller in self.STEPS.items():
            with self.subTest(step=step):
                sites = []
                for path in script_files():
                    text = code(path.read_text(encoding="utf-8-sig", errors="replace"))
                    sites += [path.name for _ in re.finditer(rf"\b{step} = yes", text)]
                self.assertEqual(sites, ["te_pa_core_effects.txt"])
                self.assertIn(f"{step} = yes", self.core[caller])

    def test_the_turns_come_after_the_movements_and_before_the_quarter_count(self):
        monthly = self.core["te_pa_monthly"]
        self.assertLess(monthly.index("te_pa_ma_turn = yes"), monthly.index("te_pa_ca_monthly = yes"))
        self.assertLess(monthly.index("te_pa_ca_monthly = yes"), monthly.index("set_variable = { name = te_pa_q_in"))
        quarter = self.core["te_pa_quarter"]
        self.assertLess(quarter.index("te_pa_ma_quarter_one = yes"), quarter.index("te_pa_ca_quarter = yes"))

    def test_the_resume_runs_inside_the_gap_before_it_goes(self):
        resume = self.core["te_pa_resume"]
        at = resume.index("te_pa_ca_resume = yes")
        self.assertLess(at, resume.index("remove_variable = te_pa_ma_gap"))
        self.assertGreater(at, resume.index("te_pa_off_gap"))
        ca = blocks(read(CA_EFFECTS))["te_pa_ca_resume"]
        walks = list(list_walks(ca, "te_pa_cas"))
        self.assertEqual(len(walks), 1)
        self.assertIn("te_pa_gen_ma_stamps_shift = yes", walks[0][1])

    def test_the_rule_off_destroys_the_rows_and_keeps_the_records(self):
        teardown = blocks(read(CA_EFFECTS))["te_pa_ca_teardown"]
        self.assertIn("clear_variable_list = te_pa_ca_rows", teardown)
        self.assertIn("destroy_container = yes", teardown)
        self.assertNotIn("clear_variable_list = te_pa_cas", teardown)
        self.assertNotIn("te_pa_ca_end", teardown)
        for _it, walk in list_walks(teardown, "te_pa_cas"):
            self.assertNotIn("destroy_container", walk)
        # the rows come back at the rule's return: rows_check makes a row for an actor with none
        check = blocks(read(CA_EFFECTS))["te_pa_ca_rows_check"]
        self.assertIn("te_pa_row_sync = yes", check)

    def test_a_revolutions_winner_takes_the_nations_actors(self):
        repair = self.core["te_pa_repair_after_civil_war"]
        at = repair.index("te_pa_ca_cw_take = yes")
        won = repair.rfind("var:te_cw_rebels_won ?= 1", 0, at)
        self.assertGreater(won, -1, "only where the revolutionaries won")
        self.assertIn("exists = scope:te_cw_loser", repair[won:at])
        take = blocks(read(CA_EFFECTS))["te_pa_ca_cw_take"]
        # the winner's own are left alone: ending them could only end the nation's, were the repair run twice
        self.assertNotIn("te_pa_ca_end", take)
        loser = inner(take, take.index("scope:te_cw_loser ?= {"))
        # a dead loser alone, as te_history_repair_after_civil_war's precedent
        self.assertIn("is_country_alive = no", inner(loser, loser.index("limit = {")))
        walk = next(body for _it, body in list_walks(loser, "te_pa_cas"))
        self.assertIn("set_parent = scope:te_pa_ca_winner", walk)
        self.assertIn("add_to_variable_list = { name = te_pa_cas target = scope:te_pa_ca_moved }", walk)
        self.assertIn("te_pa_drop = { VAR = te_pa_row }", walk)
        # seated at the winner's capital after the move (the loser's capital state may be gone)
        self.assertLess(walk.index("set_parent"), walk.index("te_pa_ca_seat = yes"))
        # the loser's list cleared after the walk, so a second run moves nothing
        self.assertGreater(loser.index("clear_variable_list = te_pa_cas"), loser.index("every_in_list"))


class LedgerTest(unittest.TestCase):
    def test_the_hosts_codes_are_its_own(self):
        used = {}
        for path in script_files():
            text = code(path.read_text(encoding="utf-8-sig", errors="replace"))
            for m in re.finditer(r"\bVERB = (\d+)\b", text):
                n = int(m.group(1))
                if n >= 700:
                    used.setdefault(n, set()).add(path.name)
        self.assertEqual(used, {700: {"te_pa_ca_effects.txt"}, 701: {"te_pa_ca_effects.txt"}},
                         "700-719 the host's, written only in te_pa_ca_effects.txt; 720-999 kept for Phase 2 and 3")

    def test_an_entry_carries_the_actors_kind_and_type(self):
        add = blocks(read(LEDGER_EFFECTS))["te_pa_ledger_add"]
        self.assertRegex(add, r"else_if = \{\s*limit = \{ scope:te_pa_l_actor \?= \{ te_pa_is_ca = yes \} \}\s*"
                              r"set_variable = \{ name = te_pa_l_akind value = 3 \}\s*"
                              r"set_variable = \{ name = te_pa_l_ca_type value = scope:te_pa_l_actor\.var:te_pa_ca_type \}")

    def test_the_end_marks_the_actors_lines_gone_by_kind_first(self):
        end = blocks(read(CA_EFFECTS))["te_pa_ca_end"]
        walk = next(body for _it, body in list_walks(end, "te_pa_ledger"))
        limit = inner(walk, walk.index("limit = {"))
        self.assertLess(limit.index("var:te_pa_l_akind ?= 3"), limit.index("var:te_pa_l_actor ?= scope:te_pa_ca_gone"))


class IncomeTest(unittest.TestCase):
    def test_the_debug_actors_income_is_a_tenths_dues(self):
        def number(rel, name):
            return float(re.search(rf"(?m)^{name} = ([\d.]+)\s*$", read(rel)).group(1))
        self.assertAlmostEqual(number(CA_VALUES, "te_pa_ca_debug_income_share"),
                               number(MA_VALUES, "te_pa_ma_dues_share") * 0.1)
        year = blocks(read(CA_VALUES))["te_pa_ca_income_year"]
        self.assertIn("var:te_pa_ca_type ?= 1", year)
        self.assertIn("te_pa_ca_home_gdp", year)
        self.assertIn("te_pa_ca_debug_income_share", year)

    def test_the_quarters_income_is_credited_as_its_own(self):
        quarter = blocks(read(CA_EFFECTS))["te_pa_ca_quarter_one"]
        self.assertIn("set_variable = { name = te_pa_ret_q value = te_pa_ca_income_quarter }", quarter)
        self.assertIn("te_pa_income = { AMOUNT = te_pa_v_ret_q SRC = ca }", quarter)
        tally = blocks(read(CORE_EFFECTS))["te_pa_tally_year"]
        self.assertRegex(tally, r"else_if = \{\s*limit = \{ te_pa_is_ca = yes \}\s*te_pa_tally_move = \{ K = inc_ca \}")


if __name__ == "__main__":
    unittest.main()
