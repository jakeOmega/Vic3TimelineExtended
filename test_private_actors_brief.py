"""The Year in Brief (docs/systems/mod_systems/private_actors.md § The Year in Brief;
common/scripted_effects/te_pa_brief_effects.txt): its kinds table held to the five places a kind is written, its verbs
to real ledger lines, its hook in the ledger's one writer, its revenue marks to their modifiers' figures, and its
panel to both of the tab's layouts."""

import os
import re
import unittest

REPO = os.path.dirname(os.path.abspath(__file__))


def _read(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8-sig") as f:
        return f.read()


def _body(text, name):
    """The body of the top-level block `name = {`, braces balanced."""
    m = re.search(r"(?m)^%s(?: = \w+)? = \{" % re.escape(name), text) if " = " not in name else \
        re.search(r"(?m)^%s \{" % re.escape(name), text)
    assert m, name
    depth, i = 0, m.end() - 1
    while True:
        c = text[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[m.end():i]
        i += 1


EFFECTS = _read("common", "scripted_effects", "te_pa_brief_effects.txt")
CUSTOM = _read("common", "customizable_localization", "te_pa_custom_loc.txt")
LOC = "".join(_read("localization", "english", f) for f in os.listdir(os.path.join(REPO, "localization", "english"))
              if f.endswith(".yml"))
LOC_KEYS = set(re.findall(r"(?m)^ ([\w.]+):\d* ", LOC))

# The header's table: code, K, what, verbs.
TABLE = re.findall(r"(?m)^#\s+(\d+)\s+(\w+)\s{2,}.*?\s{2,}([\d\- ]+?)\s{2,}", EFFECTS)


def _verbs(spec):
    out = set()
    for part in spec.split():
        if "-" in part:
            a, b = part.split("-")
            out.update(range(int(a), int(b) + 1))
        else:
            out.add(int(part))
    return out


class BriefTableTest(unittest.TestCase):
    def test_the_table_is_read(self):
        self.assertEqual([int(c) for c, _, _ in TABLE], list(range(1, len(TABLE) + 1)))
        self.assertGreaterEqual(len(TABLE), 9)

    def test_every_kind_is_written_in_each_place(self):
        note = _body(EFFECTS, "te_pa_brief_note_count")
        roll = _body(EFFECTS, "te_pa_brief_roll")
        reset = _body(EFFECTS, "te_pa_brief_add")
        line = _body(CUSTOM, "te_pa_brief_line")
        for code, k, _ in TABLE:
            with self.subTest(kind=k):
                self.assertRegex(note, r"te_pa_brief_(count|money) = \{ K = %s \}" % k)
                self.assertIn("te_pa_brief_roll_one = { K = %s CODE = %s }" % (k, code), roll)
                self.assertIn("te_pa_drop = { VAR = te_pa_br_%s_a }" % k, reset)
                self.assertRegex(line, r"var:te_pa_br_k \?= %s \}\s*localization_key = te_pa_brief_line_%s\b" % (code, k))
                self.assertIn("te_pa_brief_line_" + k, LOC_KEYS)
        # nothing written for a kind the table lacks
        kinds = {k for _, k, _ in TABLE}
        self.assertEqual(set(re.findall(r"K = (\w+) CODE", roll)), kinds)
        self.assertEqual(set(re.findall(r"te_pa_br_(\w+?)_a \}", reset)), kinds)

    def test_every_verb_is_a_ledger_line_counted_once(self):
        note = _body(EFFECTS, "te_pa_brief_note_count")
        seen = {}
        for _, k, spec in TABLE:
            for v in _verbs(spec):
                with self.subTest(verb=v):
                    self.assertIn("te_pa_ledger_verb_%d" % v, LOC_KEYS)
                    self.assertNotIn(v, seen, "verb %d in two kinds" % v)
                    seen[v] = k
        # the note tests no verb the table leaves out
        tested = {int(n) for n in re.findall(r"local_var:te_pa_br_v (?:=|>=|<=) (\d+)", note)}
        self.assertLessEqual(tested, set(seen))

    def test_the_lead_and_unknown_clauses_have_keys(self):
        for key in re.findall(r"localization_key = (te_pa_brief_\w+)", CUSTOM):
            self.assertIn(key, LOC_KEYS)
        for key in ("te_pa_brief_header", "te_pa_brief_months", "te_pa_brief_intro_tt", "te_pa_brief_first",
                    "te_pa_brief_none", "te_pa_brief_row", "te_pa_brief_who_firm", "te_pa_brief_who_firm_gone",
                    "te_pa_brief_who_ma", "te_pa_brief_who_ma_gone", "te_pa_brief_who_org", "te_pa_brief_who_ca"):
            self.assertIn(key, LOC_KEYS)


class BriefHooksTest(unittest.TestCase):
    def test_the_ledgers_one_writer_counts_each_line(self):
        ledger = _read("common", "scripted_effects", "te_pa_ledger_effects.txt")
        self.assertIn("te_pa_brief_note = { VERB = $VERB$ KNOWN = $KNOWN$ }", _body(ledger, "te_pa_ledger_add"))
        # a brief's leader is named with the ledger's own fields
        self.assertIn("te_pa_ledger_actor_fields = yes", _body(ledger, "te_pa_ledger_write"))
        self.assertIn("te_pa_ledger_actor_fields = yes", _body(EFFECTS, "te_pa_brief_roll_one"))

    def test_the_month_runs_in_the_pulse(self):
        core = _read("common", "scripted_effects", "te_pa_core_effects.txt")
        self.assertIn("te_pa_brief_init = yes", _body(core, "te_pa_monthly"))

    def test_each_tax_mark_records_its_modifiers_figure(self):
        mods = _read("common", "static_modifiers", "te_pa_modifiers.txt")
        files = {
            "attacked": _read("common", "scripted_effects", "te_pa_orgv_b_effects.txt"),
            "disobey": _read("common", "scripted_effects", "te_pa_orgv_c_effects.txt"),
            "parallel": _read("common", "scripted_effects", "te_pa_orgv_c_effects.txt"),
        }
        values = _read("common", "script_values", "te_pa_brief_values.txt")
        trig = _read("common", "scripted_triggers", "te_pa_brief_triggers.txt")
        for mod, text in files.items():
            with self.subTest(mark=mod):
                base = re.search(r"state_tax_collection_mult = -([\d.]+)", _body(mods, "te_pa_org_" + mod)).group(1)
                self.assertIn("te_pa_brief_tax_mark = { VAR = te_pa_st_br_%s BASE = %s }" % (mod, base),
                              _body(text, "te_pa_orgv_mark_" + mod))
                self.assertIn("has_modifier = te_pa_org_" + mod, _body(values, "te_pa_brief_state_withheld"))
                self.assertIn("has_variable = te_pa_st_br_" + mod, _body(trig, "te_pa_brief_tax_marked"))


class BriefPanelTest(unittest.TestCase):
    def test_both_layouts_draw_it_under_the_overview(self):
        # the owner's brief of 2026-12-12: the tab's narrative anchor, in column 1 after the overview and the petition
        # box, before Standing Orders; since 2026-12-13 What Our Actors Want comes last, so a long list of demands
        # pushes neither off the screen
        tab = _read("gui", "te_pa_tab.gui")
        self.assertEqual(tab.count("te_pa_brief_panel = {}\n"), 2)
        self.assertEqual(len(re.findall(r"te_pa_brief_panel = \{\}\s*te_pa_orders_panel = \{\}\s*(?:###[^\n]*\n\s*)*te_pa_wants_panel = \{\}",
                                        tab)), 2)
        panel = _body(re.sub(r"(?m)^\t+type ", "type ", tab), "type te_pa_brief_panel = flowcontainer")
        self.assertIn("GetList('te_pa_brief')", panel)
        # a description: no control, no player read (the tab is public)
        self.assertNotIn("GetPlayer", panel)
        self.assertNotIn("GetScriptedGui", panel)


if __name__ == "__main__":
    unittest.main()
