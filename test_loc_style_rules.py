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
        cls.rules, _ = vr.load_all()

    def test_table_covers_every_rule(self):
        self.assertEqual(sorted(self.table["rules"]), sorted(self.rules))

    def test_states_are_known(self):
        for name, entry in self.table["rules"].items():
            self.assertIn(entry["state"], {"gate", "report", "off"}, name)
            self.assertTrue(entry.get("why"), name)
            self.assertTrue(set(entry["kinds"]) <= set(lc.KINDS), name)
            for pattern in entry.get("exceptions", []):
                self.assertIsNotNone(vr.re.compile(pattern), name)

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

    def test_calibration_doc_is_current(self):
        table = vr.load_table()
        rules, _ = vr.load_all()
        fresh_table, markdown = vs.calibrate(table, rules, lc.mod_texts(), lc.vanilla_texts())
        self.assertEqual(fresh_table, table, "run: python3 scripts/analysis/vale_sync.py calibrate --write")
        self.assertEqual(vs.CALIBRATION_DOC.read_text(encoding="utf-8"), markdown,
                         "run: python3 scripts/analysis/vale_sync.py calibrate --write")


if __name__ == "__main__":
    unittest.main()
