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
- the debug actor's income is a movement's dues at a tenth's support;
- the gaps the host closed for its types: the ledger's replacing walks compare a container actor's own lines with it
  (LedgerKindTest), and a container grant (PV_GRANTS kind "ca") is read on a container alone, through parent, counted
  in the country's sums and its months moved at the rule's return (GrantKindTest).

Run: .venv/bin/python -m pytest test_pa_container_actor.py -q
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CA_EFFECTS = "common/scripted_effects/te_pa_ca_effects.txt"
CA_VALUES = "common/script_values/te_pa_ca_values.txt"
CA_TRIGGERS = "common/scripted_triggers/te_pa_ca_triggers.txt"
RB_TRIGGERS = "common/scripted_triggers/te_rb_triggers.txt"
CRIM_TRIGGERS = "common/scripted_triggers/te_crim_triggers.txt"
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
        """The debug actor (1) under its switch; Phase 2's Regional Blocs (2, te_rb_effects.txt) and Phase 3's Criminal
        Networks (3, te_crim_effects.txt) always, since their country's refresh makes and ends them (plans
        docs/superpowers/plans/2026-12-10-pa-regional-blocs.md, 2026-12-11-pa-criminal-networks.md)."""
        hosted = blocks(read(CA_TRIGGERS))["te_pa_ca_hosted"]
        self.assertEqual(re.findall(r"var:te_pa_ca_type \?= (\d+)", hosted), ["1", "2", "3"])
        self.assertIn("te_pa_ca_debug_on > 0", hosted)

    def test_an_actor_is_made_only_where_one_may_be(self):
        """Every call of te_pa_ca_make sits in a block whose limit holds te_pa_ca_may_make (no uprising's while its war
        runs) and, for the debug type, the switch."""
        calls = 0
        for path in script_files():
            text = code(path.read_text(encoding="utf-8-sig", errors="replace"))
            for m in re.finditer(r"\bte_pa_ca_make = \{ TYPE = (\d+) LEDGER = (yes|no) \}", text):
                calls += 1
                if m.group(1) == "2":
                    # a Regional Bloc: made only by its country's refresh, which runs only where te_rb_runs holds
                    # (te_pa_ca_may_make among its conditions), and writes its own 720
                    self.assertEqual((path.name, m.group(2)), ("te_rb_effects.txt", "no"))
                    self.assertIn("te_pa_ca_may_make = yes", blocks(read(RB_TRIGGERS))["te_rb_runs"])
                    continue
                if m.group(1) == "3":
                    # a Criminal Network: made only by te_crim_make, which its country's refresh calls only where
                    # te_crim_runs holds (te_pa_ca_may_make among its conditions), and writes its own 860
                    self.assertEqual((path.name, m.group(2)), ("te_crim_effects.txt", "no"))
                    self.assertIn("te_pa_ca_may_make = yes", blocks(read(CRIM_TRIGGERS))["te_crim_runs"])
                    calls_at = [c.start() for c in re.finditer(r"\bte_crim_make = yes", text)]
                    self.assertEqual(len(calls_at), 1)
                    self.assertIn("te_crim_runs = yes", inner(text, text[:calls_at[0]].rfind("limit = {")))
                    continue
                before = text[:m.start()]
                limit_at = before.rfind("limit = {")
                limit = inner(text, limit_at)
                self.assertIn("te_pa_ca_may_make = yes", limit, path.name)
                if m.group(1) == "1":
                    self.assertIn("te_pa_ca_debug_on > 0", limit)
        self.assertEqual(calls, 3, "the debug actor from te_pa_ca_monthly, a Regional Bloc from te_rb_make_in, a "
                                   "Criminal Network from te_crim_make")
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

    def test_the_row_carries_the_grants_card(self):
        """te_pa_gen_pv_row_copy reads a grant's values only on an actor of its kind (#2499): a container actor's row
        runs it as a firm's and a movement actor's do, so a container grant (PV_GRANTS kind "ca") reaches its row, and
        every other kind's grant reads 0 there (the reach analysis's container side holds it to no owner)."""
        copy = blocks(read(CA_EFFECTS))["te_pa_ca_row_copy"]
        self.assertIn("te_pa_gen_pv_row_copy = yes", copy)
        self.assertLess(copy.index("var:te_pa_row ?= {"), copy.index("te_pa_gen_pv_row_copy = yes"))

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
        # then the type's own stamps (CA_MONTH_STAMPS): the sections' resumes walk firms and the country alone
        self.assertLess(walks[0][1].index("te_pa_gen_ma_stamps_shift = yes"),
                        walks[0][1].index("te_pa_gen_ca_stamps_shift = yes"))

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
        host = {n: f for n, f in used.items() if n < 720}
        self.assertEqual(host, {700: {"te_pa_ca_effects.txt"}, 701: {"te_pa_ca_effects.txt"}},
                         "700-719 the host's, written only in te_pa_ca_effects.txt; 720-999 kept for Phase 2 and 3")
        # Phase 2's Regional Blocs: slice a's 720-739, slice b's 740-759, slice c1's 760-799, slice c2's 800-829 and
        # slice c3's 830-859, in te_rb_effects.txt (c3a's grant buttons pass theirs from te_rb_sguis.txt); the grants of
        # 2026-12-11 take 764-780 from c1's room, their buttons in te_rb_sguis.txt too; 860-999 kept for Phase 3
        for n, files in used.items():
            if n >= 860:
                # Phase 3's Criminal Networks: step 1's 860-863, step 2's 864-871 and step 3a's 872-877, in
                # te_crim_effects.txt; step 4a's 884-909 (privileges) and step 4b's 910-925 (liabilities), their buttons in
                # te_crim_sguis.txt too; step 4c's 926-930; 931-999 kept
                self.assertLess(n, 931, n)
                self.assertLessEqual(files, {"te_crim_effects.txt", "te_crim_sguis.txt"}, n)
                if n < 884:
                    self.assertEqual(files, {"te_crim_effects.txt"}, n)
            elif n >= 720:
                self.assertLessEqual(files, {"te_rb_effects.txt", "te_rb_sguis.txt"}, n)
                if n < 830 and not 764 <= n <= 780:
                    self.assertEqual(files, {"te_rb_effects.txt"}, n)

    def test_an_entry_carries_the_actors_kind_and_type(self):
        self.assertIn("te_pa_ledger_actor_fields = yes", blocks(read(LEDGER_EFFECTS))["te_pa_ledger_add"])
        add = blocks(read(LEDGER_EFFECTS))["te_pa_ledger_actor_fields"]
        self.assertRegex(add, r"else_if = \{\s*limit = \{ scope:te_pa_l_actor \?= \{ te_pa_is_ca = yes \} \}\s*"
                              r"set_variable = \{ name = te_pa_l_akind value = 3 \}\s*"
                              r"set_variable = \{ name = te_pa_l_ca_type value = scope:te_pa_l_actor\.var:te_pa_ca_type \}")

    def test_the_end_marks_the_actors_lines_gone_by_kind_first(self):
        end = blocks(read(CA_EFFECTS))["te_pa_ca_end"]
        walk = next(body for _it, body in list_walks(end, "te_pa_ledger"))
        limit = inner(walk, walk.index("limit = {"))
        self.assertLess(limit.index("var:te_pa_l_akind ?= 3"), limit.index("var:te_pa_l_actor ?= scope:te_pa_ca_gone"))


class LedgerKindTest(unittest.TestCase):
    """The ledger's line walks that find the actor's own newest line to rewrite (te_pa_ledger_add_replacing, the
    campaign's te_pa_camp_ledger_replacing and the patronage's te_pa_cm_line_prev) read a line by its actor's kind:
    a container actor's lines (te_pa_l_akind 3) are compared with it, as a firm's and a movement actor's are with
    theirs, so a container's routine money rewrites its line, and never with a firm or a movement (the engine logs a
    comparison of a container with a company)."""
    WALKS = {LEDGER_EFFECTS: "te_pa_ledger_add_replacing",
             "common/scripted_effects/te_pa_campaign_effects.txt": "te_pa_camp_ledger_replacing",
             "common/scripted_effects/te_pa_politics_effects.txt": "te_pa_cm_line_prev"}

    def test_each_walk_has_the_containers_branch_before_the_actor_is_compared(self):
        branch = re.compile(r"AND = \{\s*var:te_pa_l_akind \?= 3\s*scope:te_pa_l_actor = \{ te_pa_is_ca = yes \}\s*\}")
        for rel, name in self.WALKS.items():
            with self.subTest(walk=name):
                body = blocks(read(rel))[name]
                walk = next(b for _it, b in list_walks(body, "te_pa_ledger"))
                limit = inner(walk, walk.index("limit = {"))
                m = branch.search(limit)
                self.assertIsNotNone(m, "a container actor's own lines")
                self.assertLess(m.end(), limit.index("var:te_pa_l_actor ?= scope:te_pa_l_actor"))
                # the firm's branch still names the container out
                self.assertIn("scope:te_pa_l_actor = { te_pa_is_ma = no te_pa_is_ca = no }", limit)


class GrantKindTest(unittest.TestCase):
    """The grants (the privileges spec) for a container actor: PV_GRANTS kind "ca". None on main; what the generator
    writes for one is read here from a grant made for the test, and the hand-written sums and size read below."""

    @classmethod
    def setUpClass(cls):
        import dataclasses
        import sys
        sys.path.insert(0, str(ROOT / "scripts" / "generators"))
        import private_actors_config as cfg
        import gen_private_actors as gen
        cls.cfg, cls.gen = cfg, gen
        base = next(g for g in cfg.PV_GRANTS if g.kind == "firm" and g.resented_by.startswith("ig_"))
        cls.fake = dataclasses.replace(base, id="zzca", kind="ca", var="te_pa_pv_zzca", law_priced=True,
                                       law_legit=True)

    def with_fake(self, stamps=None):
        """PV_GRANTS with the test's container grant, and CA_MONTH_STAMPS (its month by default), put back after."""
        cfg = self.cfg
        saved = (cfg.PV_GRANTS, cfg.CA_MONTH_STAMPS)
        self.addCleanup(lambda: (setattr(cfg, "PV_GRANTS", saved[0]), setattr(cfg, "CA_MONTH_STAMPS", saved[1])))
        cfg.PV_GRANTS = saved[0] + (self.fake,)
        # the fake's month beside the stamps on main (a bloc's grants' among them, which the check needs)
        cfg.CA_MONTH_STAMPS = (self.fake.var, *saved[1]) if stamps is None else stamps

    def test_none_on_main(self):
        self.assertFalse([g.id for g in self.cfg.PV_GRANTS if g.kind == "ca"])
        # Phase 2's Regional Blocs: a bloc's own stamps (slice c2's, the AI's grant), then its grants' months and their
        # Favor's months (slice c3a, kind "bloc"), then its liabilities' months (slice c3b, imposed only: no Favor month), then
        # its last demand while Entitled (slice c3c)
        priv = [g.id for g in self.cfg.PV_GRANTS if g.kind == "bloc" and g.side == "privilege"]
        liab = [g.id for g in self.cfg.PV_GRANTS if g.kind == "bloc" and g.side == "liability"]
        # eight a side from 2026-12-11 (docs/superpowers/specs/2026-12-11-rb-grants-eight-design.md)
        self.assertEqual(priv, ["fis", "blk", "rco", "veto", "lpc", "hrc", "sez", "min"])
        self.assertEqual(liab, ["icp", "rcl", "cgr", "rcv", "rap", "apg", "gfd", "ufm"])
        self.assertEqual(self.cfg.CA_MONTH_STAMPS,
                         ("te_pa_rb_mr_m", "te_pa_rb_fc_m", "te_pa_rb_audit_m", "te_pa_rb_pvai_m",
                          *(f"te_pa_pv_{g}{s}" for g in priv for s in ("", "_fv_month")),
                          *(f"te_pa_pv_{g}" for g in liab), "te_pa_rb_ent_m",
                          # Phase 3's Criminal Networks: its privileges' months and their Favor's months (step 4a), the AI's grant
                          *(f"te_pa_pv_{g}{s}" for g in self.cfg.CRIM_PRIVILEGES for s in ("", "_fv_month")),
                          "te_pa_crim_pvai_m",
                          # its liabilities' months (step 4b, imposed only: no Favor month)
                          *(f"te_pa_pv_{g}" for g in self.cfg.CRIM_LIABILITIES),
                          # its last demand for a permanent truce (step 4c)
                          "te_pa_crim_ent_m"))

    def test_a_container_grant_is_read_on_a_container_alone_and_its_country_through_parent(self):
        self.with_fake()
        values = self.gen.render_pv_values(None)
        entr = values[values.index("te_pa_gen_pv_entr_value = {"):]
        entr = entr[:entr.index("\n}") + 2]
        self.assertRegex(entr, r"else_if = \{\s*limit = \{ te_pa_is_ca = yes \}\s*add = te_pa_gen_pv_part_zzca\s*\}")
        own = [line for line in values.splitlines() if "zzca" in line]
        self.assertFalse([line for line in own if re.search(r"\bowner\b", line)])
        self.assertTrue([line for line in own if "parent ?= { add = modifier:country_pv_zzca_cost_mult }" in line])
        copy = "\n".join(self.gen.render_pv_row_copy())
        self.assertRegex(copy, r"if = \{\s*limit = \{ te_pa_is_ca = yes \}\s*save_scope_value_as = "
                               r"\{ name = te_pa_r_pv_zzca_now value = te_pa_gen_pv_has_zzca \}")

    def test_its_resentment_walks_the_countrys_list(self):
        self.with_fake()
        effects = self.gen.render_pv_effects(None)
        self.assertRegex(effects, r"if = \{\s*limit = \{ has_variable_list = te_pa_cas \}\s*every_in_list = \{\s*"
                                  r"variable = te_pa_cas\s*limit = \{ has_tag = te_pa_ca has_variable = te_pa_init "
                                  r"has_variable = te_pa_pv_zzca \}")

    def test_its_month_moves_at_the_rule_return(self):
        self.with_fake()
        self.gen._ma_check_lists()
        lines = "\n".join(self.gen._stamps_shift_lines(self.cfg.CA_MONTH_STAMPS))
        self.assertIn("change_variable = { name = te_pa_pv_zzca add = scope:te_pa_home.var:te_pa_ma_gap }", lines)

    def test_the_generator_refuses_a_container_stamp_list_it_cannot_honour(self):
        for stamps, why in (((), "only from CA_MONTH_STAMPS"), (("te_pa_pv_zzca", "te_pa_fv_touch"), "move twice"),
                            (("te_pa_pv_zzca", "te_pa_pv_zzca"), "twice")):
            with self.subTest(stamps=stamps):
                self.with_fake(stamps)
                with self.assertRaisesRegex(ValueError, why):
                    self.gen._ma_check_lists()

    def test_the_shift_on_main_is_the_generated_one(self):
        shift = blocks(read("common/scripted_effects/te_pa_gen_effects.txt"))["te_pa_gen_ca_stamps_shift"]
        self.assertEqual(shift.strip(), "\n".join(self.gen._stamps_shift_lines(self.cfg.CA_MONTH_STAMPS)).strip())

    def test_the_country_sums_count_its_container_actors(self):
        values = blocks(read("common/script_values/te_pa_pv_values.txt"))
        for axis in ("auth", "bur", "exp", "legit"):
            with self.subTest(axis=axis):
                body = values[f"te_pa_pv_sum_{axis}"]
                guard = body.index("has_variable_list = te_pa_cas")
                walk = next(b for _it, b in list_walks(body, "te_pa_cas"))
                self.assertLess(guard, body.index("variable = te_pa_cas"))
                self.assertIn("has_tag = te_pa_ca", walk)
                self.assertIn(f"add = te_pa_gen_pv_up_{axis}_value", walk)

    def test_a_container_is_of_middling_size(self):
        size = blocks(read("common/script_values/te_pa_pv_values.txt"))["te_pa_pv_size_factor_value"]
        limit = inner(size, size.index("limit = {"))
        self.assertIn("te_pa_is_ca = no", limit)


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
