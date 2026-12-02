"""`scripts/analysis/loc_style_rules.json` and its helpers: which vendored Vale rule runs where."""
import unittest

import scripts.analysis.loc_corpus as lc
import scripts.analysis.vale_rules as vr
import scripts.analysis.vale_sync as vs


def text(value, kind="event_flavor", key="x_events.1.f"):
    return lc.Text(key, value, lc.prose(value), kind, "x_events", "te_x_l_english.yml", 1, "")


class TableTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = vr.load_table()
        cls.rules, cls.unsupported = vr.load_all()

    def test_table_covers_every_rule(self):
        self.assertEqual(sorted(self.table["rules"]), sorted([*self.rules, *(u.name for u in self.unsupported)]))

    def test_exceptions_written_for_the_vendored_rule(self):
        """A rule's local exceptions were written against one version of it. When the monthly sync takes in a
        new version, its upstream_blob stays the old one, and this fails until someone rechecks the exceptions
        and moves the blob (docs/guides/loc_ai_tells_monthly.md)."""
        import json
        for name, entry in self.table["rules"].items():
            if entry.get("exceptions"):
                package, rule = name.split(".", 1)
                source = json.loads((vr.STYLES_DIR / package / "SOURCE.json").read_text(encoding="utf-8"))
                self.assertEqual(entry.get("upstream_blob"), source["files"].get(f"{rule}.yml"),
                                 f"{name}: recheck its exceptions against the new rule, then set upstream_blob")

    def test_states_are_known(self):
        for name, entry in self.table["rules"].items():
            self.assertIn(entry["state"], {"gate", "report", "off"}, name)
            self.assertTrue(entry.get("why"), name)
            self.assertTrue(set(entry["kinds"]) <= set(lc.KINDS), name)
            for pattern in entry.get("exceptions", []):
                self.assertIsNotNone(vr.re.compile(pattern), name)

    def test_every_prose_kind_is_screened(self):
        active = [e for e in self.table["rules"].values() if e["state"] != "off"]
        screened = set().union(*(e["kinds"] for e in active))
        self.assertEqual(sorted(lc.PROSE_KINDS - screened), [])

    def test_gate_rules_quiet_on_vanilla(self):
        """The CI guard: a vanilla patch or a package update that makes a gating rule noisy fails here."""
        vanilla = lc.vanilla_texts()
        limit = self.table["thresholds"]["gate_vanilla_per_1000"]
        for name, entry in self.table["rules"].items():
            if entry["state"] == "gate":
                rate = vs.rate_per_1000(self.rules[name], entry, vanilla)
                self.assertLessEqual(rate, limit, f"{name} fires {rate:.1f} per 1,000 vanilla texts")


class ExceptionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = vr.load_table()
        cls.rules, _ = vr.load_all()
        cls.dash = cls.table["rules"]["AiTells.Dash"]

    def test_dash_attribution_excused(self):
        self.assertTrue(vr.excused(self.dash, "— Lead Propulsion Engineer"))
        self.assertTrue(vr.excused(self.dash, r'\"In my day —\"'))
        self.assertFalse(vr.excused(self.dash, "We rebuilt the port — a new dawn."))

    def test_exception_must_touch_the_hit(self):
        line = "A value (0–100) and a turn — a new dawn."
        self.assertTrue(vr.excused(self.dash, line, (line.index("–"), line.index("–") + 1)))
        self.assertFalse(vr.excused(self.dash, line, (line.index("—"), line.index("—") + 1)))

    def test_find_in_text_reads_kind_and_exceptions(self):
        rule = self.rules["AiTells.Dash"]
        flavor = text(r'\"We held the line.\"\n— Lead Engineer')
        self.assertEqual(vr.find_in_text(rule, self.dash, flavor), [])
        turn = text("We rebuilt the port — a new dawn.")
        self.assertEqual(len(vr.find_in_text(rule, self.dash, turn)), 1)
        self.assertEqual(vr.find_in_text(rule, self.dash, text("Port — dawn", kind="name", key="x_name")), [])

    def test_ignorecase_override(self):
        rule = self.rules["signs-of-ai-writing.Vocabulary"]
        entry = dict(self.table["rules"]["signs-of-ai-writing.Vocabulary"], ignorecase=True)
        self.assertEqual(len(vr.find_in_text(rule, entry, text("Delving into the archives took a year."))), 1)
        entry["ignorecase"] = False
        self.assertEqual(vr.find_in_text(rule, entry, text("Delving into the archives took a year.")), [])


class CalibrationTests(unittest.TestCase):
    def test_proposed_state(self):
        thresholds = {"gate_vanilla_per_1000": 5, "report_min_ratio": 2.0}
        self.assertEqual(vs.proposed_state({"vanilla_per_1000": 0.4, "mod_per_1000": 1.0}, thresholds), "gate")
        self.assertEqual(vs.proposed_state({"vanilla_per_1000": 9.0, "mod_per_1000": 20.0}, thresholds), "report")
        self.assertEqual(vs.proposed_state({"vanilla_per_1000": 30.0, "mod_per_1000": 13.0}, thresholds), "off")

    def test_rate_counts_only_its_kinds(self):
        rule = vr.load_all()[0]["AiTells.Dash"]
        entry = {"kinds": ["event_flavor"], "exceptions": []}
        texts = [text("A — b."), text("C."), text("D — e.", kind="tooltip", key="x_tt")]
        self.assertEqual(vs.rate_per_1000(rule, entry, texts), 500.0)

    def test_calibration_is_current(self):
        """Vanilla's rates (they move only with a snapshot rebuild) and the doc against the table."""
        table = vr.load_table()
        rules, _ = vr.load_all()
        doc = vs.CALIBRATION_DOC.read_text(encoding="utf-8")
        self.assertEqual(vs.stale_reasons(table, rules, lc.vanilla_texts(), doc), [],
                         "run: python3 scripts/analysis/vale_sync.py calibrate --write")

    def test_mod_rates_never_stale_the_table(self):
        """The mod's rates are a dated measurement: a PR that adds loc text must not go red over them."""
        table = vr.load_table()
        rules, _ = vr.load_all()
        table["rules"]["AiTells.Dash"]["mod_per_1000"] += 5.0
        vanilla = [t for t in lc.vanilla_texts() if t.kind == "event_flavor"]
        for entry in table["rules"].values():
            entry["kinds"] = ["event_flavor"]
        fresh, _ = vs.calibrate(table, rules, [], vanilla)
        for name, entry in fresh["rules"].items():
            table["rules"][name]["vanilla_per_1000"] = entry["vanilla_per_1000"]
        self.assertEqual(vs.stale_reasons(table, rules, vanilla, vs.render_doc(table)), [])

    def test_vanilla_rate_change_is_stale(self):
        table = vr.load_table()
        rules, _ = vr.load_all()
        doc = vs.render_doc(table)
        table["rules"]["AiTells.Dash"]["vanilla_per_1000"] += 1.0
        reasons = vs.stale_reasons(table, rules, lc.vanilla_texts(), doc)
        self.assertTrue(any("AiTells.Dash" in r for r in reasons), reasons)
        self.assertTrue(any("doc" in r for r in reasons), reasons)


if __name__ == "__main__":
    unittest.main()
