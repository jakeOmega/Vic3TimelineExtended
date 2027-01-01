"""companions/modern_start_2026: every country has a ruler, a flag and a sourced government."""
import csv
import json
import re
import struct
import tempfile
import unittest
from pathlib import Path

import conftest  # noqa: F401  (stands in for the game's paths)
from paradox_file_parser import ParadoxFileParser

REPO = Path(__file__).resolve().parent
MOD = REPO / "companions" / "modern_start_2026"
DATA = MOD / "data"


def table(folder):
    return [row for path in sorted((DATA / folder).glob("*.csv"))
            for row in csv.DictReader(path.read_text(encoding="utf-8-sig").splitlines())]


class ModernStartNations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nations = {row["tag"]: row for row in table("nations")}
        cls.leaders = table("leaders")
        cls.flags = table("flags")
        cls.sources = {row["key"] for row in table("sources")}

    def test_every_country_has_one_ruler(self):
        rulers = [row["tag"] for row in self.leaders if "ruler" in row["roles"].split(";")]
        self.assertEqual(sorted(rulers), sorted(self.nations))

    def test_everyone_is_an_adult_with_a_known_source(self):
        for row in self.leaders:
            with self.subTest(row["tag"], name=row["last"]):
                born = tuple(int(part) for part in row["born"].split("."))
                self.assertLessEqual(born, (2008, 1, 1))
                keys = set(row["sources"].split(";"))
                self.assertTrue(keys - {""})
                self.assertLessEqual(keys, self.sources)

    def test_sources_of_governments_are_listed(self):
        for tag, row in self.nations.items():
            self.assertLessEqual({key for key in row["sources"].split(";") if key}, self.sources, tag)

    def test_laws_follow_the_facts(self):
        """One rule for every country with a row in law_facts.csv, and its profile's law for one without."""
        script = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/history/countries").glob("te_modern_start_*.txt"))
        laws = {tag: set(re.findall(r"activate_law = law_type:law_(\w+)", block))
                for tag, block in re.findall(r"^\tc:(\w+) \?= {\n(.*?)^\t}", script, re.S | re.M)}
        facts = {r["tag"]: r for r in csv.DictReader((DATA / "law_facts.csv").read_text(encoding="utf-8").splitlines())}
        self.assertGreater(len(facts), 185)
        for tag, fact in facts.items():
            held, named = laws[tag], set(self.nations[tag]["laws"].split(";"))
            with self.subTest(tag):
                if fact["leaving_age"] and "restricted_child_labor" not in named:
                    late = int(fact["leaving_age"]) >= 15
                    self.assertIn("compulsory_secondary_education" if late else "compulsory_primary_school", held)
                self.assertNotIn("freedom_of_contract" if fact["competition"] == "yes" else "trust_busting", held)
                top = float(fact["top_tax"])
                self.assertIn("graduated_taxation" if top >= 35 else "proportional_taxation" if top else "consumption_based_taxation", held)
                if "collectivized_agriculture" not in held:
                    large = fact["large_farms"] == "yes" or fact["large_farms"] != "no" and float(fact["large_farms"]) >= 50
                    self.assertEqual(large, "commercialized_agriculture" in held)
                    self.assertNotIn("tenant_farmers", held)
                ministries = fact["ministries"].split(";")
                self.assertEqual("culture" in ministries, "ministry_of_culture" in held)
                self.assertEqual("labor" in ministries, "no_ministry_of_labor" not in held)
        examples = {"FRA": "compulsory_secondary_education", "BHT": "trust_busting", "BRZ": "ministry_of_science",
                    "GHA": "freedom_of_contract", "ISR": "ministry_of_religion", "CHI": "dirigisme"}
        for tag, law in examples.items():
            self.assertIn(law, laws[tag], tag)
        self.assertNotIn("ministry_of_religion", laws["GHA"])      # a secular state

    def test_state_religions(self):
        """Every country names one, save where state atheism does. The third test game had Saudi Arabia Shiite and Kenya animist."""
        script = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/history/countries").glob("te_modern_start_*.txt"))
        blocks = dict(re.findall(r"^\tc:(\w+) \?= {\n(.*?)^\t}", script, re.S | re.M))
        self.assertEqual(set(self.nations), set(blocks))
        faiths = {tag: re.findall(r"set_state_religion = rel:(\w+)", block) for tag, block in blocks.items()}
        for tag, block in blocks.items():
            self.assertEqual(0 if "law_state_atheism" in block else 1, len(faiths[tag]), tag)
        expected = {"ARA": "sunni", "KEN": "protestant", "SAF": "protestant", "IRN": "shiite", "PER": "shiite", "ISR": "jewish",
                    "PAK": "sunni", "OMA": "ibadi", "GEO": "orthodox", "BHT": "hindu"}
        for tag, faith in expected.items():
            if tag in faiths:
                self.assertEqual([faith], faiths[tag], tag)
        for row in csv.DictReader((DATA / "state_religions.csv").read_text(encoding="utf-8").splitlines()):
            self.assertEqual([row["religion"]], faiths[row["tag"]])
            self.assertIn(row["sources"], self.sources)

    def test_fleets_have_a_coast(self):
        """Azerbaijan's, on the Caspian, had no naval base to belong to in the third test game."""
        coasts = {m[1] for p in (REPO / "map_data/state_regions").glob("*.txt")
                  for m in re.finditer(r"^STATE_(\w+)\s*=\s*\{(.*?)^\}", p.read_text(encoding="utf-8-sig"), re.M | re.S)
                  if "naval_exit_id" in m[2]}
        for row in table("forces"):
            if row["kind"] == "fleet":
                self.assertIn(row["base"], coasts, row["tag"])

    def test_elections_come_after_the_start(self):
        for tag, row in self.nations.items():
            if row["election"]:
                self.assertGreater(tuple(int(part) for part in row["election"].split(".")), (2026, 1, 1), tag)

    def test_flags_script_matches_the_table(self):
        path = MOD / "common/coat_of_arms/coat_of_arms/zz_te_modern_start_flags_2026.txt"
        found = dict(re.findall(r'^(\w+) = \{.*?texture = "([^"]+)"', path.read_text(encoding="utf-8-sig"), re.S | re.M))
        wanted = {key: f"te_modern_start_flag_{row['picture'].removesuffix('.svg').replace('+', '_')}.dds"
                  for row in self.flags for key in row["coats_of_arms"].split()}
        self.assertEqual(found, wanted, "run tools/build_flags.py")
        self.assertLessEqual({row["tag"] for row in self.flags}, set(self.nations))

    def test_flag_textures_are_whole(self):
        folder = MOD / "gfx/coat_of_arms/textured_emblems"
        wanted = {f"te_modern_start_flag_{row['picture'].removesuffix('.svg').replace('+', '_')}.dds" for row in self.flags}
        self.assertEqual({path.name for path in folder.iterdir()}, wanted)
        size = 128 + sum(((max(1, 384 >> n) + 3) // 4) * ((max(1, 256 >> n) + 3) // 4) * 16 for n in range(9))
        for name in wanted:
            data = (folder / name).read_bytes()
            self.assertEqual((data[:4], data[84:88], len(data)), (b"DDS ", b"DXT5", size), name)
            self.assertEqual(struct.unpack("<2I", data[12:20]), (256, 384), name)

    def test_only_the_ai_line_differs_from_vanillas_abdication(self):
        """The copy must follow vanilla's interaction: after a patch, bring it up to date and keep the MOD lines."""
        vanilla = json.loads((REPO / "vanilla_parsed/common/character_interactions.json").read_text(encoding="utf-8"))
        text = (MOD / "common/character_interactions/zz_te_modern_start_abdication.txt").read_text(encoding="utf-8-sig")
        added = re.compile(r"\t\tif = \{\t# MOD.*?\n\t\t\}\n", re.S)
        self.assertEqual(1, len(added.findall(text)))
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "abdication.txt"
            copy.write_text(added.sub("", text).replace("REPLACE:", ""), encoding="utf-8")
            parser = ParadoxFileParser()
            parser.parse_file(str(copy))
        self.assertEqual(vanilla["abdicate_monarch"], json.loads(json.dumps(parser.data["abdicate_monarch"])))

    def test_governments_are_settled_to_their_election(self):
        text = (MOD / "common/scripted_effects/te_modern_start_checks.txt").read_text(encoding="utf-8-sig")
        block = text.split("te_modern_start_settle_governments = {")[1].split("\n}\n")[0]
        days = {tag: int(n) for tag, n in re.findall(r"c:(\w+) \?=.*?days = (\d+)", block, re.S)}
        self.assertEqual(90, days["HUN"])       # April 12, 2026, counted from January 12
        for tag in ("BHT", "RUS", "ARA"):       # vote in 2029, in 2030 and never
            self.assertTrue(365 <= days[tag] <= 730, tag)
        self.assertEqual(len(days), block.count("add_modifier"))
        self.assertTrue(all(0 < n <= 730 for n in days.values()))
        self.assertLessEqual(max(list(days.values()).count(n) for n in days.values() if n > 365), 4)    # no wave on one day

    def test_a_variant_of_a_law_is_asked_for_by_name(self):
        """has_law_or_variant takes a parent law only: ten checks for the People of the Book failed with an error in the fifth test game."""
        laws = json.loads((REPO / "vanilla_parsed/common/laws.json").read_text(encoding="utf-8"))
        variants = {name for name, (_, law) in laws.items() if "parent" in law}
        self.assertIn("law_people_of_the_book", variants)
        for path in (MOD / "common").rglob("*.txt"):
            asked = set(re.findall(r"has_law_or_variant = law_type:(\w+)", path.read_text(encoding="utf-8-sig")))
            self.assertEqual(set(), asked & variants, path.name)

    def test_an_election_ends_the_lock_on_a_government(self):
        text = (MOD / "common/on_actions/zz_te_modern_start_nations_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertRegex(text, r"on_election_campaign_end = \{\s+on_actions = \{\s+te_modern_start_election_held")
        self.assertIn("remove_modifier = te_modern_start_settled_government", text)

    def test_rulers_are_counted_before_they_are_put_back(self):
        text = (MOD / "common/scripted_effects/te_modern_start_nations.txt").read_text(encoding="utf-8-sig")
        month = text.split("te_modern_start_nations_month = {")[1].split("\n}\n")[0]
        self.assertLess(month.index("te_modern_start_log_rulers = yes"), month.index("te_modern_start_restore_rulers = yes"))

    def test_history_notes_every_government_for_the_opening(self):
        text = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/history/countries").glob("te_modern_start_*.txt"))
        wanted = sum(len([g for g in row["ruling"].split(";") if g]) for row in self.nations.values())
        self.assertEqual(wanted, text.count("name = te_modern_start_government target = ig:"))

    def test_everyone_has_a_faith_of_today(self):
        """Left out, it would be the culture's of 1836: Kenya's and Zambia's presidents were animists."""
        faith = {}
        for path in (MOD / "common/character_templates").glob("te_modern_start_*.txt"):
            for name, body in re.findall(r"^(te_modern_start_\w+) = \{\n(.*?)\n\}", path.read_text(encoding="utf-8-sig"), re.S | re.M):
                faith[name] = re.findall(r"\treligion = rel:(\w+)", body)
        self.assertEqual([], [name for name, found in faith.items() if len(found) != 1])
        for name, wanted in (("KEN_william_ruto", "protestant"), ("ZMB_hakainde_hichilema", "protestant"),
                             ("NIG_bola_tinubu", "sunni"), ("TTO_kamla_persad_bissessar", "hindu")):
            self.assertEqual([wanted], faith[f"te_modern_start_{name}"])

    def test_governments_stand_from_the_first_day(self):
        """The game seats others as it forms the parties: put back in the opening, before the rulers, and forgotten only at the end."""
        opening = (MOD / "common/scripted_effects/te_modern_start_nations.txt").read_text(encoding="utf-8-sig")
        opening = opening.split("te_modern_start_nations_opening = {")[1].split("\n}\n")[0]
        self.assertLess(opening.index("te_modern_start_hold_felipe = yes"), opening.index("te_modern_start_seat_governments = yes"))
        self.assertLess(opening.index("te_modern_start_seat_governments = yes"), opening.index("te_modern_start_restore_rulers = yes"))
        self.assertLess(opening.index("te_modern_start_restore_rulers = yes"), opening.index("te_modern_start_nations_opened"))
        order = (MOD / "common/on_actions/zz_te_modern_start_on_actions.txt").read_text(encoding="utf-8-sig")
        self.assertLess(order.index("te_modern_start_join_parties = yes"), order.index("te_modern_start_nations_opening = yes"))

    def test_players_get_the_first_days_repair_too(self):
        """The first tick breaks governments again: seat them a day in before players are left alone, and check them only after that."""
        events = (MOD / "events/te_modern_start_nations_events.txt").read_text(encoding="utf-8-sig")
        first_day = events.split("te_modern_start_nations.3 = {")[1].split("\n}\n")[0]
        steps = ["te_modern_start_seat_governments = yes", "te_modern_start_find_felipe = yes", "te_modern_start_restore_rulers = yes",
                 "set_global_variable = te_modern_start_first_day_over"]
        places = [first_day.index(step) for step in steps]
        self.assertEqual(places, sorted(places))
        self.assertNotIn("te_modern_start_check_governments", first_day)
        triggers = (MOD / "common/scripted_triggers/te_modern_start_nations_triggers.txt").read_text(encoding="utf-8-sig")
        self.assertIn("has_global_variable = te_modern_start_first_day_over", triggers)
        self.assertIn("has_variable = te_modern_start_own_government", triggers)

    def test_elected_successors_take_office(self):
        """Honduras, the Netherlands and Chile voted in 2025, Portugal and Costa Rica in early 2026; the winners take over after February 1."""
        def read(path):
            return (MOD / path).read_text(encoding="utf-8-sig")
        templates = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/character_templates").glob("*.txt"))
        opening = read("common/scripted_effects/te_modern_start_nations.txt").split("te_modern_start_nations_opening = {")[1].split("\n}\n")[0]
        events = read("events/te_modern_start_nations_events.txt")
        names = read("localization/english/te_modern_start_successors_l_english.yml")
        for number, tag, day in ((5, "HON", 32), (6, "NET", 53), (7, "CHL", 69), (11, "POR", 67), (12, "COS", 127)):
            self.assertIn(f"id = te_modern_start_nations.{number} days = {day} ", opening)
            event = events.split(f"te_modern_start_nations.{number} = {{")[1].split("\n}\n")[0]
            self.assertIn(f"c:{tag} ?=", event)
            old, new = (re.search(rf"{side} = (\w+)", event)[1] for side in ("OLD", "NEW"))
            group = re.search(r"GROUP = (\w+)", event)[1]
            for name in (old, new):
                self.assertEqual(1, len(re.findall(rf"^{name} = ", templates, re.M)), name)
            body = templates.split(f"\n{new} = {{")[1].split("\n}\n")[0]
            self.assertIn(f"interest_group = ig_{group}\n", body)
            for part in ("first", "last"):
                self.assertIn(f" {new}_{part}:0 ", names)

    def test_presidents_who_stayed_are_kept(self):
        """Uganda's, Portugal's and Costa Rica's lost the game's own count in January, and in reality stayed."""
        events = (MOD / "events/te_modern_start_nations_events.txt").read_text(encoding="utf-8-sig")
        event = events.split("te_modern_start_nations.10 = {")[1].split("\n}\n")[0]
        held = (MOD / "common/on_actions/zz_te_modern_start_nations_on_actions.txt").read_text(encoding="utf-8-sig")
        found = re.findall(r"c:(\w+) \?= this \}\s+te_modern_start_keep_president = \{\s+NAME = (\w+)\s+GROUP = (\w+)\s+PARTNER = (\w+)", event)
        self.assertEqual(["BUG", "POR", "COS"], [tag for tag, *_ in found])
        for tag, name, group, partner in found:
            self.assertIn(f"c:{tag} ?= this\n", held)
            templates = "".join(p.read_text(encoding="utf-8-sig") for p in (MOD / "common/character_templates").glob("*.txt"))
            self.assertIn(f"interest_group = ig_{group}\n", templates.split(f"\n{name} = {{")[1].split("\n}\n")[0])
            rows = [line for p in (MOD / "data/nations").glob("*.csv") for line in p.read_text(encoding="utf-8-sig").splitlines()
                    if line.startswith(f"{tag},")]
            self.assertEqual(1, len(rows))
            self.assertIn(f",{group};{partner},", rows[0])

    def test_every_character_has_an_ideology_for_characters(self):
        """The elected Dutch prime minister had the Intelligentsia's own in the sixth test game, which the game refused."""
        fit = {name for name, entry in json.loads((REPO / "vanilla_parsed/common/ideologies.json").read_text(encoding="utf-8")).items()
               if "character_ideology" in entry[1]}
        for path in (MOD / "common/character_templates").glob("*.txt"):
            used = set(re.findall(r"^\tideology = (?:ideology:)?(\w+)", path.read_text(encoding="utf-8-sig"), re.M))
            self.assertLessEqual(used, fit, path.name)

    def vanilla_copy(self, kind, name, path):
        """(vanilla's entry, ours without the lines marked MOD)."""
        vanilla = json.loads((REPO / f"vanilla_parsed/common/{kind}.json").read_text(encoding="utf-8"))
        text = re.sub(r"\t\tif = \{\t# MOD.*?\n\t\t\}\n", "", (MOD / path).read_text(encoding="utf-8-sig"), count=1, flags=re.S)
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "copy.txt"
            copy.write_text(text.replace("REPLACE:", ""), encoding="utf-8")
            parser = ParadoxFileParser()
            parser.parse_file(str(copy))
        return vanilla[name], json.loads(json.dumps(parser.data[name]))

    def test_only_the_ai_line_differs_from_vanillas_five_year_plan(self):
        """After a patch, bring the copy up to date and keep the MOD lines."""
        vanilla, ours = self.vanilla_copy("scripted_buttons", "je_state_and_revolution_industrialisation_plan_button",
                                          "common/scripted_buttons/zz_te_modern_start_five_year_plan.txt")
        self.assertEqual(vanilla, ours)

    def test_union_triggers_are_the_main_mods_with_the_wait_added(self):
        name = "00_a_te_modern_start_union_triggers.txt"
        self.assertLess(name, "formable_gating_triggers.txt")
        main = (REPO / "common/scripted_triggers/formable_gating_triggers.txt").read_text(encoding="utf-8-sig")
        copy = (MOD / "common/scripted_triggers" / name).read_text(encoding="utf-8-sig")

        def block(text, trigger):
            return re.search(rf"^{trigger} = \{{\n.*?^\}}", text, flags=re.M | re.S)[0]
        leader = block(main, "te_is_major_union_power")
        added = "\t# Added: everyone waits\n\tte_modern_start_neighbors_may_unite = yes\n"
        self.assertEqual(leader, block(copy, "te_is_major_union_power").replace(added, ""))
        aligned = block(copy, "te_union_bloc_aligned")
        self.assertTrue(aligned.startswith("te_union_bloc_aligned = {\n" + added))
        self.assertEqual(block(main, "te_union_bloc_aligned"), aligned.replace(added, "", 1))
        self.assertIn(added, block(copy, "te_is_major_union_power"))
        # The others ask who is outside the region, which mustn't change with the wait
        asked = "".join(f"\t\t{line}\n" for line in leader.split("\n")[1:-1])
        for trigger in ("te_union_external_pressure", "te_union_ai_outranked"):
            spelled = block(main, trigger).replace("\t\tNOT = { te_is_major_union_power = { REGION = $REGION$ } }",
                                                   f"\t\tNAND = {{\n{asked}\t\t}}")
            self.assertEqual(spelled, block(copy, trigger))

    # The main mod's tag for a nation that opens on the map under vanilla's
    SAME_NATION = {"BHA": "BHT", "NUS": "IDN", "ZHO": "CHI"}

    def test_no_country_can_form_the_nation_it_is(self):
        """The owner's China could form "China" in January 2026 (2026-12-31). The game hides only a country's own tag."""
        names = {}
        vanilla = json.loads((REPO / "vanilla_parsed/localization_english.json").read_text(encoding="utf-8"))
        names.update({key: text for key, text in vanilla.items() if re.fullmatch("[A-Z]{3}", key)})
        for root in (REPO, MOD):
            for path in (root / "localization/english").rglob("*.yml"):
                names.update(re.findall(r'^ ([A-Z]{3}):\d* "(.*?)"', path.read_text(encoding="utf-8-sig"), re.M))
        states = "".join(path.read_text(encoding="utf-8-sig") for path in (MOD / "common/history/states").glob("*.txt"))
        on_map = {names[tag]: tag for tag in set(re.findall(r"country = c:(\w+)", states))}
        formable = set(json.loads((REPO / "vanilla_parsed/common/country_formation.json").read_text(encoding="utf-8")))
        main = (REPO / "common/country_formation/te_formable_countries.txt").read_text(encoding="utf-8-sig")
        formable.update(re.findall(r"^([A-Z]{3}) = \{", main, re.M))
        same = {tag: on_map[names[tag]] for tag in formable if on_map.get(names[tag], tag) != tag}
        self.assertEqual(self.SAME_NATION, same)

    def test_no_union_takes_in_its_neighbors_at_once(self):
        """The owner's United States could found the Atlantic Union in January 2026 and annex eight allies (2026-12-31)."""
        main = (REPO / "common/country_formation/te_formable_countries.txt").read_text(encoding="utf-8-sig")
        ours = "".join(path.read_text(encoding="utf-8-sig") for path in (MOD / "common/country_formation").glob("*.txt"))
        added = "\t\t# Added: nobody joins in the first years\n\t\tte_modern_start_neighbors_may_unite = yes\n"
        for tag, body in re.findall(r"^([A-Z]{3}) = \{\n(.*?)^\}", main, re.M | re.S):
            if "is_major_formation = yes" not in body or tag == "UNE":  # needs technology of eras 11 and 12
                continue
            copy = re.search(rf"^REPLACE:{tag} = \{{\n(.*?)^\}}", ours, re.M | re.S)
            with self.subTest(tag):
                if "te_is_major_union_power" in body:
                    self.assertIn("te_union_bloc_aligned", body.split("possible = {")[1])
                    self.assertIsNone(copy)
                else:
                    self.assertIn(added, copy[1])
                    entry = copy[1].replace(added, "")
                    if tag in self.SAME_NATION:
                        rule = f"NOT = {{ c:{self.SAME_NATION[tag]} ?= this }}"
                        for line in (f"\t# Added: already this nation\n\tpotential = {{ {rule} }}\n\n",
                                     f"\t\t# Added: already this nation\n\t\t{rule}\n"):
                            self.assertEqual(1, entry.count(line))
                            entry = entry.replace(line, "")
                    self.assertEqual(body, entry)
        for tag in ("SCA", "YUG"):
            vanilla, copy = self.vanilla_copy("country_formation", tag, "common/country_formation/zz_te_modern_start_formations.txt")
            self.assertEqual(["=", "yes"], copy[1]["can_be_formation_candidate"][1].pop("te_modern_start_neighbors_may_unite"))
            for entry in (vanilla, copy):
                entry[1].pop("ai_will_do")
            self.assertEqual(vanilla, copy)

    def test_the_eus_leader_opens_on_fair_terms_with_austria(self):
        """The main mod ends a member's plan to conquer a fellow member only on fair terms. Austria left the EU in January over its plan for Germany."""
        text = (MOD / "common/history/diplomacy/te_modern_start_relations.txt").read_text(encoding="utf-8-sig")
        self.assertRegex(text, r"set_relations = \{ country = c:AUS value = [2-9]\d \}")
        rule = (REPO / "common/scripted_effects/te_diplomatic_framework_effects.txt").read_text(encoding="utf-8-sig")
        pulse = rule.split("te_df_leader_pulse = {")[1].split("\n}")[0]
        self.assertIn("te_df_drop_schemes = yes", pulse)

    def test_only_the_ai_line_differs_from_vanillas_aotearoa(self):
        vanilla, ours = self.vanilla_copy("country_formation", "AOT", "common/country_formation/zz_te_modern_start_aotearoa.txt")
        self.assertEqual({"always": ["=", "no"]}, ours[1].pop("ai_will_do")[1])
        vanilla[1].pop("ai_will_do")
        self.assertEqual(vanilla, ours)

    def test_laws_are_chosen_by_what_the_player_reads(self):
        """Some keys are not the law's name: law_equal_inheritance is shown as Forced Heirship, and the United States held it."""
        held = {}
        for path in (MOD / "common/history/countries").glob("te_modern_start_*.txt"):       # not the 1946 start's build_nations
            for tag, block in re.findall(r"^\tc:(\w+) \?= \{\n(.*?)^\t\}", path.read_text(encoding="utf-8-sig"), re.S | re.M):
                held.setdefault(tag, set()).update(re.findall(r"activate_law = law_type:(law_\w+)", block))
        self.assertLessEqual({"law_free_testation", "law_elected_bureaucrats", "law_unregulated_internet",
                              "law_minimal_privacy_protection"}, held["USA"])
        self.assertIn("law_equal_inheritance", held["FRA"])
        self.assertEqual({"USA", "GBR", "FRA", "CHI", "BHT", "ITA", "JAP", "RUS"},
                         {tag for tag, laws in held.items() if "law_professional_navy" in laws})     # shown as Capital Fleet
        self.assertEqual({"GBR", "NZL", "NET"}, {tag for tag, laws in held.items() if "law_statutory_courts" in laws})
        for tag, laws in held.items():      # Universal Citizenship is the right of soil, and needs the ministry
            if "law_multicultural" in laws:
                self.assertIn("law_ministry_of_refugee_affairs", laws, tag)
        self.assertLessEqual({"USA", "CAN", "MEX", "BRZ", "ARG"}, {tag for tag, laws in held.items() if "law_multicultural" in laws})
        self.assertIn("law_cultural_exclusion", held["ITA"])

    def test_the_law_weight_keeps_the_main_mods_part(self):
        def body(path):
            text = path.read_text(encoding="utf-8-sig")
            return re.search(r"^te_ai_mod_law_group_offset = \{\n(.*?)^\}", text, re.S | re.M)[1]
        ours = body(MOD / "common/script_values/zz_te_modern_start_law_weights.txt")
        self.assertTrue(ours.startswith(body(REPO / "common/script_values/te_ai_law_weight_values.txt")))
        laws = "".join(p.read_text(encoding="utf-8-sig") for p in (REPO / "common/laws").glob("*.txt"))
        group = set(re.findall(r"^(law_\w+) = \{\n\tgroup = lawgroup_state_power", laws, re.M))
        self.assertEqual(group, set(re.findall(r"type = law_type:(\w+)", ours)))


if __name__ == "__main__":
    unittest.main()
