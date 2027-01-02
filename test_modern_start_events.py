"""companions/modern_start_2026: nothing decided long before 2026 is told as news, and what could still happen stays possible
(docs/old_events_method.md there)."""
import json
import re
import tempfile
import unittest
from pathlib import Path

from paradox_file_parser import ParadoxFileParser

REPO = Path(__file__).resolve().parent
MOD = Path(__file__).resolve().parent / "companions" / "modern_start_2026"
MARKS = {"law_council_republic": "rcw_russian_faction", "law_presidential_republic": "monarchy_stamped_out_var",
         "law_parliamentary_republic": "monarchy_stamped_out_var", "law_corporate_state": "monarchy_stamped_out_var"}


def read(path: str) -> str:
    return re.sub(r"#.*", "", (MOD / path).read_text(encoding="utf-8-sig"))


def block(text: str, name: str) -> str:
    return text.split(f"\n{name} = {{\n")[1].split("\n}")[0]


class ModernStartOldEvents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.countries = {}
        for path in sorted((MOD / "common/history/countries").glob("*.txt")):
            for m in re.finditer(r"^\tc:(\w+) \?= \{\n(.*?)^\t\}", read(path.relative_to(MOD)), re.M | re.S):
                cls.countries[m[1]] = cls.countries.get(m[1], "") + m[2]
        cls.extra = read("common/history/extra_history.txt")
        cls.effects = read("common/scripted_effects/te_modern_start_old_events.txt")
        cls.entries = read("common/journal_entries/te_modern_start_retired_entries.txt") + read(
            "common/journal_entries/zz_te_modern_start_entries_read_last.txt")
        cls.events = read("events/00_te_modern_start_retired_events.txt")

    def having(self, law: str) -> set[str]:
        return {tag for tag, body in self.countries.items() if f"law_type:{law}\n" in body}

    def test_no_law_of_history_is_told_as_news(self):
        """In the tenth test game China had The Dictatorship of the Proletariat, and 142 republics Stamp Out Monarchism, on day one."""
        for law, mark in MARKS.items():
            for tag in self.having(law):
                with self.subTest(tag, law=law):
                    self.assertIn(f"\t\tset_variable = {mark}\n\t\tactivate_law = law_type:{law}\n\t\tremove_variable = {mark}\n",
                                  self.countries[tag])
        self.assertGreater(len(self.having("law_presidential_republic")), 90)

    def test_council_republics_open_with_their_revolutions_over(self):
        """State and Revolution is for a revolution that has just won. In the long test game it drove Vietnam and Laos into civil war."""
        over = set(re.findall(r"te_modern_start_concluded_revolution = \{ TAG = (\w+) \}", self.effects))
        self.assertEqual(self.having("law_council_republic"), over)
        self.assertEqual(set(re.findall(r"te_modern_start_revolution_over = \{ TAG = (\w+) \}", self.effects)), over)
        self.assertNotIn("type = je_state_and_revolution", self.effects)

    def test_the_opening_runs_them(self):
        opening = block(self.effects, "te_modern_start_old_events_opening")
        for effect in ("te_modern_start_old_armies", "te_modern_start_settled_revolutions", "te_modern_start_no_old_kings"):
            self.assertIn(f"{effect} = yes", opening)
        self.assertIn("te_modern_start_old_events_opening = yes",
                      block(read("common/on_actions/zz_te_modern_start_on_actions.txt"), "te_modern_start_opening"))

    def test_a_country_founded_later_finds_the_old_business_done(self):
        self.assertIn("\tevery_country = { te_modern_start_old_business = yes }\n", self.extra)
        self.assertIn("set_variable = te_modern_start_old_business_done\n", block(self.effects, "te_modern_start_old_business"))
        actions = read("common/on_actions/zz_te_modern_start_old_events_on_actions.txt")
        self.assertRegex(actions, r"on_monthly_pulse_country = \{\s*on_actions = \{\s*te_modern_start_new_country\s*\}")
        handler = block(actions, "te_modern_start_new_country")
        self.assertRegex(handler, r"NOT = \{ has_variable = te_modern_start_old_business_done \}")
        for effect in ("te_modern_start_old_business", "te_modern_start_old_armies"):
            self.assertIn(f"{effect} = yes", handler)

    def test_no_country_opens_a_debate_it_has_finished(self):
        """In January 2026 19 countries won the Mental Health Crisis and 7 lost Digital Rights. The entries stay closed there now."""
        won = {tag for tag in self.having("law_rehabilitation_focused_criminal_justice") if int(re.search(
            r"institution = institution_social_security level = (\d)", self.countries[tag])[1]) >= 4}
        lost = self.having("law_intrusive_surveillance") & self.having("law_ministry_of_intelligence_and_security")
        self.assertEqual((19, 7), (len(won), len(lost)))
        self.assertIn("GER", won)
        self.assertIn("RUS", lost)
        triggers = read("common/scripted_triggers/te_modern_start_old_events_triggers.txt")
        for entry, event, trigger in (("je_mental_health", "mental_health_events.200", "te_modern_start_mental_health_won"),
                                      ("je_digital_rights", "surveillance_events.100", "te_modern_start_digital_rights_lost")):
            text = re.sub(r"#.*", "", (REPO / f"common/journal_entries/{entry}.txt").read_text(encoding="utf-8-sig"))
            outcome = next(o for o in text.split("\toutcome = {")[1:] if event in o)
            ending = " ".join(outcome.split("trigger = {", 1)[1].split("\n\t\t}\n")[0].split())
            self.assertEqual(ending, " ".join(block(triggers, trigger).split()), entry)
            for gate in ("is_shown_when_inactive", "possible"):
                body = " ".join(text.split(f"\t{gate} = {{\n")[1].split("\n\t}\n")[0].split())
                self.assertIn(f"NAND = {{ {ending} }}", body, f"{entry} {gate}")

    def test_living_standards_settle_before_an_entry_reads_them(self):
        self.assertRegex(self.extra, r"every_country = \{ te_modern_start_hold_entries = yes \}")
        self.assertIn("te_modern_start_hold_entries = yes", block(
            read("common/on_actions/zz_te_modern_start_old_events_on_actions.txt"), "te_modern_start_new_country"))
        held = block(self.effects, "te_modern_start_hold_entries")
        entry = (REPO / "common/journal_entries/timeline_extended_journal_entries.txt").read_text(
            encoding="utf-8-sig").split("je_state_collapse = {")[1].split("\n}")[0]
        vanilla = json.loads((REPO / "vanilla_parsed/common/journal_entries.json").read_text(encoding="utf-8"))
        for variable, reader in (("state_collapse_held", entry), ("completed_sol_je", str(vanilla["je_sol_1"]))):
            self.assertIn(f"set_variable = {{ name = {variable} days = 60 }}", held)
            self.assertIn(variable, reader)

    def test_every_language_reform_says_what_it_reforms(self):
        """Without a kind of reform, the yearly pool would ask for one (extra_law_events.25)."""
        told = {m[1] for m in re.finditer(r"\n\tc:(\w+) \?= \{\n(.*?)\n\t\}", self.extra, re.S)
                if re.search(r"type = amendment_langreform_(national_script|simplification|revival)\b", m[2])}
        self.assertEqual(self.having("law_state_led_language_reform"), told)

    def test_retired_entries_never_open(self):
        bodies = dict(re.findall(r"^REPLACE:(\w+) = \{\n(.*?)^\}", self.entries, re.M | re.S))
        self.assertEqual(len(bodies), self.entries.count("REPLACE:"), "an entry is there twice")
        hidden = bodies.pop("je_spain_provisional_government")
        self.assertRegex(hidden, r"flags = \{ hidden invalid_outcome \}[^}]*trigger = \{\s*always = yes")
        for name, body in bodies.items():
            for part in ("is_shown_when_inactive", "possible"):
                self.assertRegex(body, part + r" = \{\s*always = no\s*\}", name)
        contextless = {name for name, group in json.loads((REPO / "vanilla_parsed/common/journal_entry_groups.json").read_text(
            encoding="utf-8")).items() if "'context': ['=', 'none']" in str(group)}
        self.assertIn("je_group_global_international_situations", contextless)
        for name, body in {**bodies, "je_spain_provisional_government": hidden}.items():  # or the load log has a line for each
            self.assertRegex(body, r"activation_description = \{\s*always = yes\s*\}", name)
            if re.search(r"group = (\w+)", body)[1] in contextless:
                self.assertRegex(body, r"should_be_involved = \{\s*always = no\s*\}", name)
        self.assertLessEqual({"je_scotland_yard", "je_urbanization_events_2", "je_the_red_scare", "je_communism_1", "je_gran_colombia",
                              "je_la_plata", "je_south_america_migration", "je_central_america_migration", "je_sagrada_familia"}, set(bodies))

    def test_an_entry_the_main_mod_replaces_too_is_read_after_it(self):
        """Of two REPLACEs the game is taken to keep the one in the file whose name sorts last."""
        last = {}
        for folder in (REPO, MOD):
            for path in (folder / "common/journal_entries").glob("*.txt"):
                for name in re.findall(r"^REPLACE:(\w+) = \{", path.read_text(encoding="utf-8-sig"), re.M):
                    last[name] = max(last.get(name, ("", "")), (path.name, str(folder)))
        for name in re.findall(r"^REPLACE:(\w+) = \{", self.entries, re.M):
            self.assertEqual(str(MOD), last[name][1], name)

    def test_a_one_party_state_without_a_vote_due_is_not_sent_to_the_polls(self):
        """The law calls an election three months on as it passes, and history runs what a law does."""
        for tag in self.having("law_single_party_state"):
            body = self.countries[tag]
            self.assertIn("set_next_election_date = ", body.split("law_type:law_single_party_state")[1], tag)

    def test_state_atheism_starts_no_campaign(self):
        self.assertRegex(block(self.effects, "te_modern_start_old_events_opening"), r"\tremove_modifier = antireligious_policies")

    def test_the_law_of_monarchy_waits_for_the_first_day_to_end(self):
        """Every country holds it for a moment as the game loads. Otherwise it is vanilla's, with the main mod's two lines."""
        ours = read("common/laws/te_modern_start_monarchy.txt")
        self.assertEqual(ours.count("te_past_start_date = yes"), 3)
        injected = [m for path in sorted((REPO / "common/laws").glob("*.txt")) for m in re.findall(
            r"^\w+:law_monarchy = \{\n(.*?)^\}", path.read_text(encoding="utf-8-sig"), re.M | re.S)]
        injected = [re.sub(r"\s+", " ", i).strip() for i in injected]
        weight = [i for i in injected if i.startswith("ai_enact_weight_modifier = { value = 0 ")]
        self.assertEqual([i for i in injected if i not in weight],
                         ["modifier = { country_legislative_override_capacity_add = 1 }"], "copy the main mod's change into our law")
        self.assertEqual(len(weight), 1)
        self.assertIn(weight[0], re.sub(r"\s+", " ", ours), "copy the main mod's AI weight into our law")
        line = "\t\tcountry_legislative_override_capacity_add = 1\n"
        union = "\t\tadd = te_ai_ig_bonus_law_weight\n"
        self.assertEqual((ours.count(line), ours.count(union)), (1, 1))
        parser = ParadoxFileParser()
        with tempfile.TemporaryDirectory() as folder:
            law = Path(folder) / "law.txt"
            law.write_text(ours.replace(line, "").replace(union, "").replace("te_past_start_date = yes", "game_date > 1836.1.1").replace("REPLACE:", ""),
                           encoding="utf-8")
            parser.parse_file(str(law))
        vanilla = json.loads((REPO / "vanilla_parsed/common/laws.json").read_text(encoding="utf-8"))["law_monarchy"]
        self.assertEqual(json.loads(json.dumps(parser.data["law_monarchy"])), vanilla)

    def test_old_decisions_are_hidden(self):
        decisions = read("common/decisions/te_modern_start_retired_decisions.txt")
        bodies = dict(re.findall(r"^REPLACE:(\w+) = \{\n(.*?)^\}", decisions, re.M | re.S))
        self.assertEqual(set(bodies), {"skyscraper_decision", "revive_olympic_games_decision"})
        for name, body in bodies.items():
            for part in ("is_shown", "possible"):
                self.assertRegex(body, part + r" = \{\s*always = no\s*\}", name)
        vanilla = json.loads((REPO / "vanilla_parsed/common/decisions.json").read_text(encoding="utf-8"))
        flags = {"decision_move_capital_to_buda": "budapest_made_capital_var", "mon_build_biljarda": "biljarda_built",
                 "france_annex_savoy": "fra_annexed_savoy", "sell_savoy": "fra_annexed_savoy",
                 "princely_state_decision": "princely_state_decision_taken"}
        for name, flag in flags.items():
            self.assertIn(flag, str(vanilla[name]["is_shown"] if "is_shown" in vanilla[name] else vanilla[name][1]["is_shown"]), name)
            self.assertRegex(self.extra + self.effects, rf"set_(global_)?variable = {flag}\b", name)
        self.assertLessEqual(set(bodies), set(vanilla))

    def test_what_can_still_happen_is_not_retired(self):
        for name in ("je_state_and_revolution", "je_abolish_monarchy", "je_social_revolution", "je_andean_federation"):
            self.assertNotIn(f"REPLACE:{name} ", self.entries)
        for event in ("communism.2", "communism.1"):
            self.assertNotRegex(self.events, rf"(?m)^{re.escape(event)} = ")

    def test_retired_events_never_fire(self):
        bodies = dict(re.findall(r"^([a-z_]+\.\d+) = \{\n(.*?)^\}", self.events, re.M | re.S))
        self.assertEqual(len(bodies), len(re.findall(r"^[a-z_]+\.\d+ = \{", self.events, re.M)), "an event is there twice")
        # France chose a dynasty as the game loaded; a France that crowns a king in play still does
        self.assertRegex(bodies.pop("french_pretenders.7"), r"\ttrigger = \{\s*te_past_start_date = yes\s*\}")
        for event, body in bodies.items():
            self.assertRegex(body, r"\ttrigger = \{\s*always = no\s*\}", event)
            self.assertRegex(self.events, rf"namespace = {event.split('.')[0]}\n")
        self.assertIn("caudillo.1", bodies)


if __name__ == "__main__":
    unittest.main()
