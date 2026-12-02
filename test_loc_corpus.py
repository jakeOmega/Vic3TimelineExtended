"""`scripts/analysis/loc_corpus.py`: kinds, chains, prose, sentences, and the two corpora."""
import unittest

import scripts.analysis.loc_corpus as lc


class KindTests(unittest.TestCase):
    def test_kind_of_event_keys(self):
        f = "te_banking_l_english.yml"
        cases = {
            "banking_cycle_events.3.t": "event_title",
            "banking_cycle_events.3.d": "event_desc",
            "banking_cycle_events.3.d_cause_war": "event_desc",
            "banking_cycle_events.3.f": "event_flavor",
            "banking_cycle_events.3.f2": "event_flavor",
            "banking_cycle_events.3.a": "event_option",
            "banking_cycle_events.3.e": "event_option",
            "banking_cycle_events.3.b_tt": "tooltip",
            "banking_cycle_events.3.tt_1": "tooltip",
        }
        for key, kind in cases.items():
            self.assertEqual(lc.kind_of(key, f), kind, key)

    def test_kind_of_other_keys(self):
        cases = {
            ("concept_banking_rate_target_desc", "te_banking_l_english.yml"): "concept_desc",
            ("law_statutory_courts_desc", "te_laws_l_english.yml"): "law_desc",
            ("border_dispute_resolved_modifier_desc", "te_modifiers_l_english.yml"): "modifier_desc",
            ("setting_te_space_race_desc", "te_rules_l_english.yml"): "setting_desc",
            ("notification_te_launch_desc", "te_space_l_english.yml"): "notification",
            ("je_strategic_reserve_reason", "te_sr_l_english.yml"): "je_text",
            ("sr_buy_button", "te_sr_l_english.yml"): "button",
            ("sr_buy_button_desc", "te_sr_l_english.yml"): "button",
            ("sr_hub_capacity_tt", "te_sr_l_english.yml"): "tooltip",
            ("sr_hub_capacity_tooltip", "te_sr_l_english.yml"): "tooltip",
            ("fusion_power_desc", "te_technologies_l_english.yml"): "tech_desc",
            ("railways_desc", "game/localization/english/inventions_l_english.yml"): "tech_desc",
            ("country_prestige_add_desc", "game/localization/english/modifiers_l_english.yml"): "modifier_desc",
            ("fusion_power_desc", "te_misc_l_english.yml"): "entity_desc",
            ("pm_bessemer_process_desc", "te_production_methods_l_english.yml"): "entity_desc",
        }
        for (key, f), kind in cases.items():
            self.assertEqual(lc.kind_of(key, f), kind, key)

    def test_kind_of_name_by_length(self):
        self.assertEqual(lc.kind_of("building_te_hub", "te_sr_l_english.yml", "Strategic Reserve Hub"), "name")
        self.assertEqual(lc.kind_of("te_sr_intro", "te_sr_l_english.yml",
                                    "The hub buys goods while prices are low and sells them back."), "other")

    def test_kinds_are_known(self):
        self.assertTrue(lc.PROSE_KINDS < set(lc.KINDS))
        self.assertIn("entity_desc", lc.PROSE_KINDS)  # buildings, methods, monuments: the bulk of drafted prose
        for kind in ("event_title", "button", "name", "other"):
            self.assertNotIn(kind, lc.PROSE_KINDS)


class ChainTests(unittest.TestCase):
    def test_chain_of_event_is_namespace(self):
        self.assertEqual(lc.chain_of("banking_cycle_events.3.d", "te_banking_l_english.yml"), "banking_cycle_events")

    def test_chain_of_other_is_file(self):
        self.assertEqual(lc.chain_of("sr_hub_capacity_tt", "te_sr_l_english.yml"), "te_sr_l_english.yml")
        self.assertEqual(lc.chain_of("sr_hub_capacity_tt", "game/localization/english/x_l_english.yml"),
                         "x_l_english.yml")

    def test_chain_of_other_without_file_falls_back_to_key_prefix(self):
        self.assertEqual(lc.chain_of("sr_hub_capacity_tt", ""), "sr")


class ProseTests(unittest.TestCase):
    def test_a_format_code_with_digits_is_markup(self):
        self.assertNotIn("indent", lc.prose("#indent_newline:3 The harvest failed.#!"))

    def test_prose_hides_markup(self):
        text = lc.prose("[ROOT.GetCountry.GetName] fell $em_key$ #b sharply#!")
        for fragment in ("GetName", "em_key", "#b", "#!"):
            self.assertNotIn(fragment, text)
        self.assertIn("sharply", text)

    def test_sentences_with_quotes(self):
        self.assertEqual(lc.sentences(lc.prose(r'\"We ask for more.\" He left.')),
                         ['"We ask for more."', "He left."])

    def test_sentences_inside_one_voice(self):
        # A one-voice flavor is one quoted paragraph; its sentences still count.
        self.assertEqual(len(lc.sentences(lc.prose(r'\"I signed the counts. That is how it is done.\"'))), 2)

    def test_attribution_is_its_own_sentence(self):
        self.assertEqual(lc.sentences(lc.prose(r'\"We held.\"\n— Lead Engineer'))[-1], "— Lead Engineer")
        self.assertEqual(lc.sentences(lc.prose(r'\"We held.\" — Lead Engineer'))[-1], "— Lead Engineer")

    def test_abbreviation_does_not_split(self):
        self.assertEqual(len(lc.sentences("The U.S. markets fell. Then they rose.")), 2)

    def test_words_skip_markup_and_escapes(self):
        words = lc.words(lc.prose(r"One.\nTwo [GetName] $x$."))
        self.assertEqual(words, ["one", "two"])


class CorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = lc.mod_texts()
        cls.vanilla = lc.vanilla_texts()

    def test_mod_texts_scope(self):
        self.assertGreater(len(self.mod), 10000)
        for t in self.mod:
            self.assertNotRegex(t.file, r"_generated_|te_unused_|te_debug")
            self.assertNotRegex(t.key, r"^(?:te_debug|TE_DEBUG|te_tp_|te_tax_debug)")
            self.assertIn(t.kind, lc.KINDS)
            self.assertGreater(t.line, 0)

    def test_vanilla_texts_loads(self):
        self.assertGreater(len(self.vanilla), 100000)
        flavor = [t for t in self.vanilla if t.kind == "event_flavor"]
        self.assertGreater(len(flavor), 2000)
        # Every prose kind the mod has, vanilla has too, so each can be compared like with like.
        vanilla_kinds = {t.kind for t in self.vanilla}
        for kind in lc.PROSE_KINDS:
            self.assertIn(kind, vanilla_kinds)
        self.assertTrue(all(t.file.endswith("_l_english.yml") for t in self.vanilla))
        self.assertTrue(all(t.line == 0 and t.trailing == "" for t in self.vanilla[:100]))


if __name__ == "__main__":
    unittest.main()
