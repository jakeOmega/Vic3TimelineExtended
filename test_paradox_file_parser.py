import contextlib
import io
import itertools
import json
import os
import sys
import tempfile
import unittest

from mod_state import ModState, parse_loc_line, parser_for, split_loc_line
from paradox_file_parser import ParadoxFileParser


class ParadoxFileParserTests(unittest.TestCase):
    def setUp(self):
        self.parser = ParadoxFileParser()

    def test_tokenize(self):
        text = """
        # This is a comment
        key = value
        { nested_key = nested_value }
        """
        tokens = self.parser.tokenize(text)
        expected_tokens = [
            "key",
            "=",
            "value",
            "{",
            "nested_key",
            "=",
            "nested_value",
            "}",
        ]
        self.assertEqual(tokens, expected_tokens)

    def test_calculate_depths(self):
        tokens = [
            "{",
            "key",
            "=",
            "value",
            "{",
            "nested_key",
            "=",
            "nested_value",
            "}",
            "}",
        ]
        depths = self.parser.calculate_depths(tokens)
        expected_depths = [0, 1, 1, 1, 1, 2, 2, 2, 1, 0]
        self.assertEqual(depths, expected_depths)

    def test_extract_tokens_within_braces(self):
        tokens = [
            "{",
            "key",
            "=",
            "value",
            "{",
            "nested_key",
            "=",
            "nested_value",
            "}",
            "}",
        ]
        extracted_tokens = self.parser.extract_tokens_within_braces(tokens)
        expected_tokens = [
            "key",
            "=",
            "value",
            "{",
            "nested_key",
            "=",
            "nested_value",
            "}",
        ]
        self.assertEqual(extracted_tokens, expected_tokens)

    def test_is_value_simple(self):
        tokens = ["key", "=", "value"]
        is_simple = self.parser.is_value_simple(tokens)
        self.assertTrue(is_simple)

    def test_is_value_dictionary(self):
        tokens = ["key", "=", "{", "nested_key", "=", "nested_value", "}"]
        is_dictionary = self.parser.is_value_dictionary(tokens)
        self.assertTrue(is_dictionary)

    def test_parse_value_dictionary(self):
        tokens = ["{", "nested_key", "=", "nested_value", "}"]
        value, remaining_tokens = self.parser.parse_value(tokens)
        expected_value = {"nested_key": ("=", "nested_value")}
        expected_remaining_tokens = []
        self.assertEqual(value, expected_value)
        self.assertEqual(remaining_tokens, expected_remaining_tokens)

    def test_parse_value_nested_dictionary(self):
        tokens = ["{", "nested_key", "=", "{", "key", "=", "value", "}", "}"]
        value, remaining_tokens = self.parser.parse_value(tokens)
        expected_value = {"nested_key": ("=", {"key": ("=", "value")})}
        expected_remaining_tokens = []
        self.assertEqual(value, expected_value)
        self.assertEqual(remaining_tokens, expected_remaining_tokens)

    def test_format_data_to_string_with_list(self):
        data = ["value1", "value2", "value3"]
        expected_output = "value1\nvalue2\nvalue3"
        output = self.parser.format_data_to_string(data)
        self.assertEqual(output, expected_output)

    def test_format_data_to_string_with_dict(self):
        data = {
            "key1": "value1",
            "key2": "value2",
            "key3": "value3",
        }
        expected_output = "key1 = value1\nkey2 = value2\nkey3 = value3"
        output = self.parser.format_data_to_string(data)
        self.assertEqual(output, expected_output)

    def test_format_data_to_string_with_nested_dict(self):
        data = {
            "key1": (
                "=",
                {
                    "nested_key1": ("=", "nested_value1"),
                    "nested_key2": (">", "nested_value2"),
                },
            )
        }
        expected_output = "key1 = {\n    nested_key1 = nested_value1\n    nested_key2 > nested_value2\n}"
        output = self.parser.format_data_to_string(data)
        self.assertEqual(output, expected_output)

    def test_format_data_to_string_complex(self):
        data = {
            "if": (
                "=",
                {
                    "limit": (
                        "=",
                        {
                            "scope:interest_group": (
                                "=",
                                [
                                    {
                                        "is_interest_group_type": (
                                            "=",
                                            "ig_petty_bourgeoisie",
                                        )
                                    },
                                    {
                                        "is_interest_group_type": (
                                            "=",
                                            "ig_armed_forces",
                                        )
                                    },
                                ],
                            )
                        },
                    ),
                    "add": ("=", "50"),
                },
            )
        }
        expected_output = "if = {\n    limit = {\n        scope:interest_group = {\n            is_interest_group_type = ig_petty_bourgeoisie\n            is_interest_group_type = ig_armed_forces\n        }\n    }\n    add = 50\n}"
        output = self.parser.format_data_to_string(data)
        self.assertEqual(output, expected_output)

    # -----------------------------------------------------------------
    # Vanilla-syntax constructs the parser previously rejected, leading to
    # whole files being silently skipped on load. Added when fixing the
    # post-restart parse-warnings sweep (May 2026).
    # -----------------------------------------------------------------
    def test_tokenize_rgb_color_literal(self):
        """`rgb{ 62 77 100 }` in cultures/00_cultures.txt is one token."""
        text = "color = rgb{ 62 77 100 }"
        tokens = self.parser.tokenize(text)
        self.assertEqual(tokens, ["color", "=", "rgb{ 62 77 100 }"])

    def test_tokenize_hsv_color_literal_still_works(self):
        """Regression: existing hsv/hsv360 support must not break."""
        text = "color = hsv360{ 20 80 80 }"
        tokens = self.parser.tokenize(text)
        self.assertEqual(tokens, ["color", "=", "hsv360{ 20 80 80 }"])

    def test_tokenize_named_color_list(self):
        """`color = list "rcw_breakaway_colors"` (1.15 vanilla
        05_russia_scripted_effects.txt and 05_russian_civil_war_scripted_effects.txt)
        is one value: before, `list` read as a key with no operator and both
        files failed to parse."""
        text = 'create_country = {\n\tcolor = list "rcw_breakaway_colors"\n\ttier = kingdom\n}'
        self.assertEqual(self.parser.tokenize(text)[3:6], ["color", "=", 'list "rcw_breakaway_colors"'])
        parsed = self.parser.parse_object(self.parser.tokenize("{" + text + "}"))[0]
        self.assertEqual(parsed["create_country"][1]["color"], ("=", 'list "rcw_breakaway_colors"'))
        # A key named `list`, or a word ending in it, is unchanged.
        self.assertEqual(self.parser.tokenize('list = "x" every_in_list "y"'),
                         ["list", "=", '"x"', "every_in_list", '"y"'])

    def test_tokenize_at_substitution_expression(self):
        """`@[hazardous_terrain_factor]` in script_values is one token.
        Without this the parser drops the brackets and mis-tokenizes the
        expression as two separate tokens, breaking object-key alignment.
        """
        text = "multiply = @[hazardous_terrain_factor]"
        tokens = self.parser.tokenize(text)
        self.assertEqual(tokens, ["multiply", "=", "@[hazardous_terrain_factor]"])

    def test_tokenize_top_level_at_constant_unchanged(self):
        """Regression: `@max_battles = 4` (no brackets) keeps working."""
        text = "@max_battles = 4"
        tokens = self.parser.tokenize(text)
        self.assertEqual(tokens, ["@max_battles", "=", "4"])

    def test_is_value_dictionary_ignores_nested_conditionals(self):
        """A value is a *dict* only if a conditional appears at depth 0
        relative to the outer braces. A list of anonymous objects
        (`{ { x = 1 } { x = 2 } }`) has conditionals only at depth 1+
        and must classify as a list, not a dict."""
        tokens_dict = ["{", "key", "=", "value", "}"]
        tokens_list_of_anon = ["{", "{", "x", "=", "1", "}", "{", "x", "=", "2", "}", "}"]
        self.assertTrue(self.parser.is_value_dictionary(tokens_dict))
        self.assertFalse(self.parser.is_value_dictionary(tokens_list_of_anon))

    def test_parse_value_anonymous_objects_in_list(self):
        """`{ { type = custom_text } { type = name_list } }` -> list of two dicts.
        This is the vanilla ship_name_definitions / decisions / terrain shape
        that previously made the parser raise."""
        tokens = ["{", "{", "type", "=", "custom_text", "}",
                       "{", "type", "=", "name_list", "}", "}"]
        value, remaining = self.parser.parse_value(tokens)
        self.assertEqual(value, [
            {"type": ("=", "custom_text")},
            {"type": ("=", "name_list")},
        ])
        self.assertEqual(remaining, [])

    def test_parse_value_simple_list_still_works(self):
        """Regression: a list of scalar tokens stays a list of strings."""
        tokens = ["{", "general", "}"]
        value, remaining = self.parser.parse_value(tokens)
        self.assertEqual(value, ["general"])

    def test_parse_value_mixed_anonymous_object_and_dict_value(self):
        """Real vanilla shape: `properties = { { type = X name_list = { Y Z } } }`
        — nested object containing both a scalar key and a list-valued key."""
        tokens = ["{",
                  "{",
                    "type", "=", "name_list",
                    "name_list", "=", "{", "Y", "Z", "}",
                  "}",
                  "}"]
        value, remaining = self.parser.parse_value(tokens)
        self.assertEqual(value, [
            {"type": ("=", "name_list"), "name_list": ("=", ["Y", "Z"])},
        ])

    def test_missing_mod_override_directory_is_silent(self):
        """Registering an entity type in mod_paths without an on-disk override
        is a legitimate pattern — it reserves the slot so future mod content
        can override vanilla. As long as the base game directory exists,
        ModState must NOT print a warning for the absent mod-side dir."""
        with tempfile.TemporaryDirectory() as tmp:
            base_root = os.path.join(tmp, "base")
            mod_root = os.path.join(tmp, "mod")
            os.makedirs(os.path.join(base_root, "cultures"))
            # Write a minimal valid culture so the parser has something to read.
            with open(os.path.join(base_root, "cultures", "00_a.txt"), "w") as f:
                f.write("test_culture = {\n\tcolor = rgb{ 1 2 3 }\n}\n")
            # mod dir for the same entity type intentionally does NOT exist.
            base_dirs = {"Cultures": os.path.join(base_root, "cultures")}
            mod_dirs  = {"Cultures": os.path.join(mod_root,  "cultures")}

            buf = io.StringIO()
            old_stdout = sys.stdout
            sys.stdout = buf
            try:
                ms = ModState(base_dirs, mod_dirs)
            finally:
                sys.stdout = old_stdout
            output = buf.getvalue()
            self.assertNotIn(
                "Mod directory not found", output,
                f"Spurious warning printed: {output!r}",
            )
            self.assertIn("test_culture", ms.mod_parsers["Cultures"].data)

    def test_dummy(self):
        d1 = {"key1": ("=", "value1")}
        d2 = {"key1": ("=", "value1")}
        comparison = d1 == d2
        assert comparison


def _collect_operators(node, found=None):
    """Every operator token in a parsed tree (tuples are (op, value))."""
    if found is None:
        found = set()
    if isinstance(node, tuple) and len(node) >= 2:
        found.add(node[0])
        _collect_operators(node[1], found)
    elif isinstance(node, dict):
        for value in node.values():
            _collect_operators(value, found)
    elif isinstance(node, list):
        for item in node:
            _collect_operators(item, found)
    return found


class ParserSemanticsTests(unittest.TestCase):
    """Issue #241: comparison operators, repeated keys, duplicate top-level
    keys, `#` inside strings, and escape-aware localization values."""

    REPO = os.path.dirname(os.path.abspath(__file__))

    def setUp(self):
        self.parser = ParadoxFileParser()

    def _parse_block(self, text):
        return self.parser.parse_object(self.parser.tokenize("{" + text + "}"))[0]

    def _normalized_block(self, text):
        return self.parser._normalize_data(self._parse_block(text))

    # -- operators ----------------------------------------------------------
    def test_tokenize_keeps_not_equal_exists_and_double_equal_operators(self):
        """`!` and `?` used to belong to no token class and were dropped, so
        `x != 0` tokenized as `x = 0`."""
        tokens = self.parser.tokenize("x != 0\npower_bloc ?= { a = b }\ny == z\nw<=1")
        self.assertEqual(tokens, [
            "x", "!=", "0",
            "power_bloc", "?=", "{", "a", "=", "b", "}",
            "y", "==", "z",
            "w", "<=", "1",
        ])

    def test_parse_object_preserves_comparison_operators(self):
        obj = self._parse_block("x != 0 power_bloc ?= { a = b } y == z gdp >= 5")
        self.assertEqual(obj, {
            "x": ("!=", "0"),
            "power_bloc": ("?=", {"a": ("=", "b")}),
            "y": ("==", "z"),
            "gdp": (">=", "5"),
        })

    def test_real_mod_files_keep_comparison_operators(self):
        """The mod sites named in #241: `!= 0` in script_values/modified.txt,
        `!= this` in treaty_articles, `power_bloc ?= {` in extra_laws."""
        cases = {
            "common/script_values/modified.txt": "!=",
            "common/treaty_articles/extra_treaty_articles.txt": "!=",
            "common/laws/extra_laws.txt": "?=",
        }
        for rel, op in cases.items():
            path = os.path.join(self.REPO, rel)
            if not os.path.isfile(path):
                self.skipTest(f"{rel} not present")
            parser = ParadoxFileParser()
            parser.parse_file(path, apply_directives=False)
            self.assertIn(op, _collect_operators(parser.data), rel)

    # -- repeated keys --------------------------------------------------------
    def test_repeated_keys_keep_each_siblings_operator(self):
        """List conversion used to rewrite every earlier sibling's operator
        with the current key's: `gdp > 1000` became `gdp = 1000`."""
        obj = self._parse_block("gdp > 1000 has_law = law_type:a has_law = law_type:b")
        self.assertEqual(obj, [
            {"gdp": (">", "1000")},
            {"has_law": ("=", "law_type:a")},
            {"has_law": ("=", "law_type:b")},
        ])
        self.assertEqual(self.parser._normalize_data(obj), {
            "gdp": (">", "1000"),
            "has_law": [("=", "law_type:a"), ("=", "law_type:b")],
        })

    def test_repeated_key_with_mixed_operators_keeps_each_entry_operator(self):
        self.assertEqual(
            self._normalized_block("x > 1 x < 5 x != 3"),
            {"x": [(">", "1"), ("<", "5"), ("!=", "3")]},
        )

    def test_identical_duplicates_are_appended_not_collapsed(self):
        """`add = 5 add = 5 add = 3` is three script-value steps, not two."""
        obj = self._parse_block("add = 5 add = 5 add = 3")
        self.assertEqual(obj, [
            {"add": ("=", "5")}, {"add": ("=", "5")}, {"add": ("=", "3")},
        ])
        self.assertEqual(
            self.parser._normalize_data(obj),
            {"add": [("=", "5"), ("=", "5"), ("=", "3")]},
        )

    def test_identical_duplicate_blocks_and_late_duplicates_are_kept(self):
        self.assertEqual(
            self._normalized_block("add_modifier = { name = a } add_modifier = { name = a }"),
            {"add_modifier": [("=", {"name": ("=", "a")}), ("=", {"name": ("=", "a")})]},
        )
        # A duplicate that only appears after another key already repeated.
        self.assertEqual(
            self._normalized_block("a = 1 a = 2 b = 3 b = 3"),
            {"a": [("=", "1"), ("=", "2")], "b": [("=", "3"), ("=", "3")]},
        )

    def test_unique_keys_still_parse_to_a_dict(self):
        self.assertEqual(self._parse_block("a = 1 b > 2"), {"a": ("=", "1"), "b": (">", "2")})

    # -- comments -------------------------------------------------------------
    def test_tokenize_hash_inside_string_is_not_a_comment(self):
        tokens = self.parser.tokenize('desc = "Cost: #N 5 #!" # a real comment\nnext = 1')
        self.assertEqual(tokens, ["desc", "=", '"Cost: #N 5 #!"', "next", "=", "1"])

    def test_tokenize_unterminated_quote_still_cuts_at_hash(self):
        """Fallback for a line whose quote never closes: the old split() rule."""
        self.assertEqual(self.parser._strip_comment('x = "oops # not'), 'x = "oops ')
        self.assertEqual(self.parser._strip_comment("x = 1 # c"), "x = 1 ")
        self.assertEqual(self.parser._strip_comment("# whole line"), "")

    # -- files ----------------------------------------------------------------
    def _write(self, tmp, name, text):
        path = os.path.join(tmp, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def test_parse_file_duplicate_top_level_key_first_wins_and_warns(self):
        """The engine keeps the first copy and logs `Duplicated key`; a script
        value keeps its last. parse_file(apply_directives=True) used to hand
        the list to merge_data and drop the whole file with AttributeError."""
        text = "a = { x = 1 }\nb = { y = 1 }\na = { x = 2 }\n"
        for apply_directives, script_values in itertools.product((True, False), repeat=2):
            with self.subTest(apply_directives=apply_directives, script_values=script_values):
                with tempfile.TemporaryDirectory() as tmp:
                    path = self._write(tmp, "dup.txt", text)
                    parser = ParadoxFileParser(script_values=script_values)
                    with self.assertLogs("paradox_file_parser", level="WARNING") as logs:
                        parser.parse_file(path, apply_directives=apply_directives)
                    self.assertEqual(parser.data, {
                        "a": ("=", {"x": ("=", "2" if script_values else "1")}),
                        "b": ("=", {"y": ("=", "1")}),
                    })
                    self.assertEqual(len(logs.output), 1)
                    self.assertIn("dup.txt", logs.output[0])
                    self.assertIn("more than once: a (", logs.output[0])

    def test_parse_file_without_duplicates_does_not_warn(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "ok.txt", "a = { x = 1 }\nb = { y = 1 }\n")
            with self.assertNoLogs("paradox_file_parser", level="WARNING"):
                ParadoxFileParser().parse_file(path)

    def test_parse_file_repeated_inject_blocks_fold_in_order(self):
        """extra_companies_vanilla_updates.txt injects each company twice
        (phase 1 / phase 2). Both blocks must survive, as if in two files."""
        mod_text = (
            "INJECT:c = { building_types = { a } }\n"
            "INJECT:c = { building_types = { b } bonus = { x = 1 } }\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            mod_path = self._write(tmp, "mod.txt", mod_text)
            base_path = self._write(tmp, "base.txt", "c = { building_types = { v } }\n")
            # Mod path (ModState.parse_mod_file): directives kept, value folded.
            mod = ParadoxFileParser()
            with self.assertNoLogs("paradox_file_parser", level="WARNING"):
                mod.parse_file(mod_path, apply_directives=False)
            self.assertEqual(mod.data, {"INJECT:c": ("=", {
                "building_types": ("=", ["a", "b"]),
                "bonus": ("=", {"x": ("=", "1")}),
            })})
            # Directive path: folded block injects into the earlier definition.
            full = ParadoxFileParser()
            full.parse_file(base_path)
            full.parse_file(mod_path)
            self.assertEqual(full.data, {"c": ("=", {
                "building_types": ("=", ["v", "a", "b"]),
                "bonus": ("=", {"x": ("=", "1")}),
            })})

    def test_merge_data_applies_directives_from_a_mod_file(self):
        """ModState flow: vanilla via parse_file(), mod via parse_mod_file
        (apply_directives=False) then merge_data() with INJECT:/REPLACE:."""
        vanilla = "law_a = { x = 1 tags = { p } }\nlaw_b = { y = 1 }\n"
        mod = (
            "INJECT:law_a = { z = 3 tags = { q } }\n"
            "REPLACE:law_b = { y = 2 }\n"
            "law_c = { w > 1 w < 9 }\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            parser = ParadoxFileParser()
            parser.parse_file(self._write(tmp, "vanilla.txt", vanilla))
            mod_parser = ParadoxFileParser()
            mod_parser.parse_file(self._write(tmp, "mod.txt", mod), apply_directives=False)
            parser.merge_data(mod_parser.data)
        self.assertEqual(parser.data, {
            "law_a": ("=", {"x": ("=", "1"), "tags": ("=", ["p", "q"]), "z": ("=", "3")}),
            "law_b": ("=", {"y": ("=", "2")}),
            "law_c": ("=", {"w": [(">", "1"), ("<", "9")]}),
        })

    # -- INJECT into a script-value field -----------------------------------
    IG_VANILLA = (
        "ig_x = {\n"
        "\tcolor = { 1 2 3 }\n"
        "\tfemale_agitator_chance = {\n"
        "\t\tvalue = 0.01\n"
        "\t\tif = { limit = { a = yes } add = 0.02 }\n"
        "\t}\n"
        "}\n"
    )
    # ig_feminism.py's shape: vanilla's lines restated, then the mod's branch.
    IG_INJECT = (
        "INJECT:ig_x = {\n"
        "\tfemale_agitator_chance = {\n"
        "\t\tvalue = 0.01\n"
        "\t\tif = { limit = { a = yes } add = 0.02 }\n"
        "\t\tif = { limit = { b = yes } add = 0.1 }\n"
        "\t}\n"
        "}\n"
    )

    def _merged(self, *texts, mod_state_flow, script_values=False):
        """Parse `texts` as consecutive files: through parse_file alone, or
        the way ModState loads a mod file (apply_directives=False, then
        merge_data). Returns the merged data."""
        with tempfile.TemporaryDirectory() as tmp:
            parser = ParadoxFileParser(script_values=script_values)
            parser.parse_file(self._write(tmp, "0.txt", texts[0]))
            for i, text in enumerate(texts[1:], 1):
                path = self._write(tmp, f"{i}.txt", text)
                if mod_state_flow:
                    mod = ParadoxFileParser(script_values=script_values)
                    mod.parse_file(path, apply_directives=False)
                    parser.merge_data(mod.data)
                else:
                    parser.parse_file(path)
        return parser.data

    def _agitator_chance(self, *texts, mod_state_flow):
        data = self._merged(*texts, mod_state_flow=mod_state_flow)
        return data["ig_x"][1]["female_agitator_chance"]

    def test_inject_replaces_a_script_value_field(self):
        """An injected script value replaces the field (read in game,
        2026-10-10). Merged, the parser summed the restated `value` to 0.02
        and dropped the restated branch as a duplicate."""
        expected = ("=", {
            "value": ("=", "0.01"),
            "if": [
                ("=", {"limit": ("=", {"a": ("=", "yes")}), "add": ("=", "0.02")}),
                ("=", {"limit": ("=", {"b": ("=", "yes")}), "add": ("=", "0.1")}),
            ],
        })
        for mod_state_flow in (False, True):
            with self.subTest(mod_state_flow=mod_state_flow):
                self.assertEqual(
                    self._agitator_chance(
                        self.IG_VANILLA, self.IG_INJECT, mod_state_flow=mod_state_flow
                    ),
                    expected,
                )

    def test_later_inject_of_a_script_value_field_wins(self):
        """The in-game read itself: a later INJECT setting `value = 0` over
        an earlier one setting `value = 1` gave 0, in separate files or one."""
        first = "INJECT:ig_x = { female_agitator_chance = { value = 1 } }\n"
        second = "INJECT:ig_x = { female_agitator_chance = { value = 0 } }\n"
        expected = ("=", {"value": ("=", "0")})
        for mod_state_flow in (False, True):
            with self.subTest(files=2, mod_state_flow=mod_state_flow):
                self.assertEqual(
                    self._agitator_chance(
                        self.IG_VANILLA, first, second, mod_state_flow=mod_state_flow
                    ),
                    expected,
                )
            with self.subTest(files=1, mod_state_flow=mod_state_flow):
                self.assertEqual(
                    self._agitator_chance(
                        self.IG_VANILLA, first + second, mod_state_flow=mod_state_flow
                    ),
                    expected,
                )

    def test_inject_still_sums_a_modifier_block(self):
        """Only a script-value field is replaced: a modifier block's lines
        still sum (confirmed in game), beside a replaced `ai_will_do`."""
        data = self._merged(
            "law_a = { modifier = { x_add = 0.5 } ai_will_do = { value = 10 } }\n",
            "INJECT:law_a = { modifier = { x_add = -0.5 } ai_will_do = { value = 3 } }\n",
            mod_state_flow=True,
        )
        self.assertEqual(data["law_a"], ("=", {
            "modifier": ("=", {"x_add": ("=", "0.0")}),
            "ai_will_do": ("=", {"value": ("=", "3")}),
        }))

    # -- INJECT an outcome into a 1.15 journal entry -------------------------
    JE_ONE = (
        "je_x = {\n\tgroup = g\n"
        "\toutcome = { header = a trigger = { x = yes } }\n}\n"
    )
    JE_TWO = (
        "je_x = {\n\tgroup = g\n"
        "\toutcome = { header = a }\n\toutcome = { header = b }\n}\n"
    )

    def _outcome_headers(self, *texts, mod_state_flow):
        data = self._merged(*texts, mod_state_flow=mod_state_flow)
        body = data["je_x"][1]
        self.assertEqual(body["group"], ("=", "g"))  # the rest of the entry survives
        entries = body["outcome"]
        if not isinstance(entries, list):
            entries = [entries]
        return [e[1]["header"][1] for e in entries]

    def test_injected_outcome_is_another_outcome(self):
        """`outcome` is one entry per block (REPEATED_ENTRY_FIELDS): an
        injected one joins the entry's, whether it had one outcome (which the
        merge used to rewrite: header a became c and kept a's trigger) or
        several (which the injected one used to replace)."""
        one = "INJECT:je_x = { outcome = { header = c } }\n"
        two = "INJECT:je_x = { outcome = { header = c } outcome = { header = d } }\n"
        cases = [
            (self.JE_ONE, one, ["a", "c"]),
            (self.JE_ONE, two, ["a", "c", "d"]),
            (self.JE_TWO, one, ["a", "b", "c"]),
            (self.JE_TWO, two, ["a", "b", "c", "d"]),
        ]
        for base, inject, expected in cases:
            for mod_state_flow in (False, True):
                with self.subTest(base=base, inject=inject, mod_state_flow=mod_state_flow):
                    self.assertEqual(
                        self._outcome_headers(base, inject, mod_state_flow=mod_state_flow),
                        expected,
                    )
        # The first outcome keeps its own fields.
        data = self._merged(self.JE_ONE, one, mod_state_flow=True)
        self.assertIn("trigger", data["je_x"][1]["outcome"][0][1])
        self.assertNotIn("trigger", data["je_x"][1]["outcome"][1][1])

    def test_injected_outcome_in_the_same_file(self):
        self.assertEqual(
            self._outcome_headers(
                self.JE_ONE + "INJECT:je_x = { outcome = { header = c } }\n",
                mod_state_flow=False,
            ),
            ["a", "c"],
        )

    def test_replace_of_outcome_still_replaces(self):
        self.assertEqual(
            self._outcome_headers(
                self.JE_TWO, "INJECT:je_x = { REPLACE:outcome = { header = c } }\n",
                mod_state_flow=True,
            ),
            ["c"],
        )

    def test_inject_block_with_a_repeated_key_keeps_the_entity(self):
        """parse_file's own directive pass hands the INJECT's body over
        un-normalized when a key repeats in it; that used to replace the
        whole entity (`group` was lost)."""
        data = self._merged(
            self.JE_ONE,
            "INJECT:je_x = { scripted_button = s1 scripted_button = s2 }\n",
            mod_state_flow=False,
        )
        body = data["je_x"][1]
        self.assertEqual(body["group"], ("=", "g"))
        self.assertEqual(body["scripted_button"], [("=", "s1"), ("=", "s2")])

    # -- INJECT into a script value -------------------------------------------
    SV_VANILLA = (
        "sv_x = {\n"
        "\tvalue = 1\n"
        "\tmultiply = 2\n"
        "\tmultiply = 3\n"
        "\tif = { limit = { a = yes } add = 2 }\n"
        "\telse_if = { limit = { b = yes } add = 3 }\n"
        "}\n"
    )
    SV_INJECT = (
        "INJECT:sv_x = {\n"
        "\tvalue = 5\n"
        "\tmultiply = 4\n"
        "\tif = { limit = { c = yes } add = 4 }\n"
        "\tif = { limit = { c = yes } add = 4 }\n"
        "\tadd = { value = 6 desc = X }\n"
        "}\n"
    )

    @staticmethod
    def _branch(flag, amount):
        return ("=", {"limit": ("=", {flag: ("=", "yes")}), "add": ("=", amount)})

    def test_inject_into_a_script_value_appends_its_steps(self):
        """A script value runs every step in turn, an INJECT's after the
        entity's own, so each repeated step is appended: one onto one
        (`value`), several onto one (`if`), one onto several (`multiply`),
        identical steps both kept. Merged, `value` summed to 6, a single
        injected `if` fused into vanilla's (ai_power_bloc_identity_score)
        and several replaced it (war_support_from_journal_entries)."""
        expected = ("=", {
            "value": [("=", "1"), ("=", "5")],
            "multiply": [("=", "2"), ("=", "3"), ("=", "4")],
            "if": [self._branch("a", "2"), self._branch("c", "4"), self._branch("c", "4")],
            "else_if": self._branch("b", "3"),
            "add": ("=", {"value": ("=", "6"), "desc": ("=", "X")}),
        })
        for mod_state_flow in (False, True):
            with self.subTest(mod_state_flow=mod_state_flow):
                data = self._merged(
                    self.SV_VANILLA, self.SV_INJECT,
                    mod_state_flow=mod_state_flow, script_values=True,
                )
                self.assertEqual(data["sv_x"], expected)

    def test_mod_state_appends_script_value_steps(self):
        """ModState gives Script Values the step rule on a full load, on
        reload_mod, and in parse_mod_file's fold of a file that injects the
        same script value twice. Other types keep the field rule."""
        with tempfile.TemporaryDirectory() as tmp:
            vanilla_dir = os.path.join(tmp, "vanilla")
            mod_dir = os.path.join(tmp, "mod")
            os.makedirs(vanilla_dir)
            os.makedirs(mod_dir)
            self._write(vanilla_dir, "values.txt", "sv_x = { if = { limit = { a = yes } add = 2 } }\n")
            self._write(mod_dir, "zz_values.txt", (
                "INJECT:sv_x = { if = { limit = { c = yes } add = 4 } }\n"
                "INJECT:sv_x = { if = { limit = { d = yes } add = 5 } }\n"
            ))
            expected = ("=", {"if": [
                self._branch("a", "2"), self._branch("c", "4"), self._branch("d", "5"),
            ]})
            ms = ModState({"Script Values": vanilla_dir}, {"Script Values": mod_dir})
            self.assertEqual(ms.get_data("Script Values")["sv_x"], expected)
            ms.reload_mod({"Script Values": mod_dir})
            self.assertEqual(ms.get_data("Script Values")["sv_x"], expected)
        self.assertTrue(parser_for("Script Values").script_values)
        self.assertFalse(parser_for("Interest Groups").script_values)

    # -- localization ---------------------------------------------------------
    def test_parse_loc_line_reads_escaped_quotes_whole(self):
        """The old rule cut at the second `"`, so a value with `\"` read back
        as a lone backslash (augmentation_events.* in te_events_l_english.yml)."""
        line = r' augmentation_events.4.d:0 "Leaders say humanity is \"playing God\" and demand limits."'
        self.assertEqual(
            parse_loc_line(line),
            ("augmentation_events.4.d", r'Leaders say humanity is \"playing God\" and demand limits.'),
        )
        self.assertEqual(parse_loc_line(r' k:1 "\"a,\" b said.\n\n\"c\"" # "not this"'),
                         ("k", r'\"a,\" b said.\n\n\"c\"'))

    def test_parse_loc_line_plain_and_versioned_keys(self):
        self.assertEqual(parse_loc_line(' key:0 "value"  # trailing'), ("key", "value"))
        self.assertEqual(parse_loc_line('key: "value"'), ("key", "value"))
        self.assertEqual(parse_loc_line(' key:0 "  padded  "'), ("key", "padded"))
        self.assertEqual(parse_loc_line(' key:0 ""'), ("key", ""))

    def test_parse_loc_line_skips_header_comments_and_unquoted_lines(self):
        for line in (
            "l_english:",
            "﻿l_english:",
            " # section: notes",
            "# plain: comment",
            "",
            "   ",
            " key_without_value:0",
            " key_without_value:0 bare",
            ' two words: "x"',
            r' unterminated:0 "never closes \"',
        ):
            self.assertIsNone(parse_loc_line(line), repr(line))

    def test_split_loc_line_returns_raw_value_and_trailing_comment(self):
        """concept_reference_audit reads `# REVIEWED` suppressions from the
        text after the closing quote; an escaped quote must not end it early."""
        line = r' k:0 "He said \"go\"" # REVIEWED 2026-05-09: rationale' + "\n"
        self.assertEqual(
            split_loc_line(line),
            ("k", r'He said \"go\"', " # REVIEWED 2026-05-09: rationale"),
        )
        self.assertEqual(split_loc_line(' k:0 " padded "'), ("k", " padded ", ""))
        self.assertIsNone(split_loc_line("l_english:"))

    def test_add_localization_reads_subdirectories_but_not_replace(self):
        # Vanilla keeps state names in english/map/, IG names in
        # english/interest_groups/, ... — the engine reads those, so ModState
        # must too. `replace/` is the override layer callers load last.
        with tempfile.TemporaryDirectory() as tmp:
            files = {
                "a_l_english.yml": ' top:0 "Top"\n shared:0 "from a"\n',
                "map/states_l_english.yml": ' STATE_X:0 "State X"\n',
                "map/deeper/more_l_english.yml": ' deep:0 "Deep"\n',
                "z_l_english.yml": ' shared:0 "from z"\n',
                "replace/r_l_english.yml": ' top:0 "Replaced"\n',
                "map/notes.txt": ' not_loc:0 "ignored"\n',
            }
            for rel, body in files.items():
                path = os.path.join(tmp, *rel.split("/"))
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as f:
                    f.write("l_english:\n" + body)
            ms = ModState({}, {})
            ms.add_localization(tmp)
            self.assertEqual(ms.localization, {
                "top": "Top", "shared": "from z", "STATE_X": "State X", "deep": "Deep",
            })
            ms.add_localization(os.path.join(tmp, "replace"))
            self.assertEqual(ms.localization["top"], "Replaced")

    def test_add_localization_end_to_end(self):
        text = (
            "﻿l_english:\n"
            " # SECTION: one\n"
            ' plain:0 "Hello"\n'
            r' quoted:0 "She said \"go.\""' "\n"
            "# comment line\n"
            ' spaced: "  trimmed "\n"'
        )
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "x_l_english.yml"), "w", encoding="utf-8") as f:
                f.write(text)
            ms = ModState({}, {})
            ms.add_localization(tmp)
        self.assertEqual(ms.localization, {
            "plain": "Hello",
            "quoted": r'She said \"go.\"',
            "spaced": "trimmed",
        })



class LinearParserTests(unittest.TestCase):
    """The index-based parser (see the note above ParadoxFileParser.parse_value)
    must keep every behavior of the token-slicing one it replaced — including
    the odd ones below, whose expected values were produced by that old
    implementation — while parsing in linear time."""

    def _parse(self, *texts, apply_directives=True):
        parser = ParadoxFileParser()
        with tempfile.TemporaryDirectory() as tmp:
            for i, text in enumerate(texts):
                path = os.path.join(tmp, f"{i}.txt")
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
                parser.parse_file(path, apply_directives=apply_directives)
        return parser.data

    def test_bare_close_brace_in_value_position_is_the_value(self):
        self.assertEqual(self._parse("a = } b = 1"),
                         {"a": ("=", "}"), "b": ("=", "1")})

    def test_block_left_open_closes_at_end_of_file(self):
        self.assertEqual(self._parse("a = { b = 1 c = { d"),
                         {"a": ("=", {"b": ("=", "1"), "c": ("=", ["d"])})})

    def test_unmatched_close_brace_ends_the_file(self):
        self.assertEqual(self._parse("a = 1 } b = 2"), {"a": ("=", "1")})

    def test_anonymous_objects_in_a_list(self):
        self.assertEqual(self._parse("x = { { a = 1 } { b = 2 } }"),
                         {"x": ("=", {"a": ("=", "1"), "b": ("=", "2")})})

    def test_token_list_api_returns_remaining_tokens(self):
        value, rest = self.parser_value(["{", "a", "b", "}", "tail", "="])
        self.assertEqual((value, rest), (["a", "b"], ["tail", "="]))
        value, rest = self.parser_value(["{", "k", ">", "1", "}", "}"])
        self.assertEqual((value, rest), ({"k": (">", "1")}, ["}"]))
        with self.assertRaises(IndexError):
            ParadoxFileParser().parse_value([])
        with self.assertRaises(ValueError):
            ParadoxFileParser().parse_object(["{", "k", "v", "}"])

    def parser_value(self, tokens):
        return ParadoxFileParser().parse_value(tokens)

    # A list that mixes names with keyed entries: vanilla's on-actions write
    # `events = { a.1 delay = { days = 5 } a.2 }`. The object parse rejected
    # it and the whole file was dropped from the store (#1697).

    def test_on_action_list_with_a_delay_parses_in_source_order(self):
        text = (
            "on_x = {\n"
            "\tevents = { a.1 delay = { days = 5 } a.2 }\n"
            "\ton_actions = { on_y delay = { days = 1 } on_z }\n"
            "\ttrigger = { always = yes }\n"
            "}\n"
            "on_after = { events = { b.1 } }\n"
        )
        data = self._parse(text)
        delay5 = {"delay": ("=", {"days": ("=", "5")})}
        delay1 = {"delay": ("=", {"days": ("=", "1")})}
        self.assertEqual(data["on_x"][1]["events"], ("=", ["a.1", delay5, "a.2"]))
        self.assertEqual(data["on_x"][1]["on_actions"], ("=", ["on_y", delay1, "on_z"]))
        self.assertEqual(data["on_x"][1]["trigger"], ("=", {"always": ("=", "yes")}))
        # The rest of the file is still read.
        self.assertEqual(data["on_after"], ("=", {"events": ("=", ["b.1"])}))

    def test_mixed_list_keeps_every_delay_and_nested_blocks_in_order(self):
        delay = lambda n: {"delay": ("=", {"days": ("=", n)})}  # noqa: E731
        self.assertEqual(
            self._parse("x = { a delay = { days = 5 } { c d } b delay = { days = 7 } e }"),
            {"x": ("=", ["a", delay("5"), ["c", "d"], "b", delay("7"), "e"])},
        )
        # A delay before the first item, and a list that ends on one.
        self.assertEqual(self._parse("x = { delay = { days = 1 } b }"),
                         {"x": ("=", [delay("1"), "b"])})
        self.assertEqual(self._parse("x = { b delay = { days = 1 } }"),
                         {"x": ("=", ["b", delay("1")])})

    def test_list_of_lists_parses(self):
        # `{ x y }` inside a list went through the object parse and raised.
        self.assertEqual(self._parse("x = { { p q } { r s } }"),
                         {"x": ("=", [["p", "q"], ["r", "s"]])})

    def test_mixed_list_survives_the_snapshot_json_round_trip(self):
        import vanilla_parsed
        value = self._parse("x = { a.1 delay = { days = 5 } a.2 }")
        self.assertTrue(vanilla_parsed._strict_equal(
            vanilla_parsed.decode(json.loads(json.dumps(vanilla_parsed.encode(value)))), value))

    def test_what_still_fails_still_fails(self):
        # A bare word at a file's top level, or an operator where a list item
        # should be, is still an error, raised as a ValueError. So is a bare
        # word beside any key but `delay` (MIXED_LIST_KEYS): there it is most
        # likely a missing `=`, and a typo must stay a parse failure.
        for text in ("a b = 1", "x = { a = 1 = }",
                     "x = { is_at_war = yes has_law law_x }", "x = { a = b c }",
                     "x = { a {} b = 1 }", "x = { a b > 2 }", "x = { { p q = 1 } }",
                     "x = { a.1 delay = { days = 5 } trigger = { always = yes } a.2 }"):
            with self.subTest(text=text), self.assertRaises(ValueError) as ctx, \
                    contextlib.redirect_stdout(io.StringIO()):
                self._parse(text)
            self.assertIs(type(ctx.exception), ValueError)

    def test_blocks_that_parsed_before_parse_the_same(self):
        # The object parse runs first, so input it accepted is untouched,
        # quirks included: an empty anonymous block in a list is a dict.
        self.assertEqual(self._parse("x = { a {} }"), {"x": ("=", ["a", {}])})
        self.assertEqual(self._parse("x = { {} }"), {"x": ("=", [{}])})
        self.assertEqual(self._parse("x = { a = 1 b = { c } }"),
                         {"x": ("=", {"a": ("=", "1"), "b": ("=", ["c"])})})

    def test_inject_later_in_the_same_file_sees_the_raw_value(self):
        # merge_data normalizes only after every key of the file is written,
        # as it did when it re-normalized the whole table.
        self.assertEqual(
            self._parse("c = { { a = { a ?= 2 } a = yes a ?= 2 } } INJECT:c = { 1 q }"),
            {"c": ("=", [{"a": [("=", {"a": ("?=", "2")}), ("=", "yes"), ("?=", "2")]},
                         "1", "q"])},
        )

    def test_inject_across_files_and_replace(self):
        data = self._parse(
            "a = { x = 1 }\nb = { y = 1 }",
            "INJECT:a = { z = 2 }\nREPLACE:b = { w = 3 }",
        )
        self.assertEqual(data, {
            "a": ("=", {"x": ("=", "1"), "z": ("=", "2")}),
            "b": ("=", {"w": ("=", "3")}),
        })

    def test_try_and_or_create_directives(self):
        """The 1.12 digest's other three directives (#1170): TRY_REPLACE and
        TRY_INJECT act like REPLACE and INJECT on an entry that exists and
        create nothing when it doesn't; INJECT_OR_CREATE injects or creates.
        Before, `TRY_REPLACE:b` stayed a key of its own, spelled with the
        prefix, and `b` kept its old body."""
        files = (
            "a = { x = 1 }\nb = { y = 1 }",
            "TRY_INJECT:a = { z = 2 }\nTRY_REPLACE:b = { w = 3 }\n"
            "TRY_INJECT:c = { q = 1 }\nTRY_REPLACE:d = { q = 1 }\n"
            "INJECT_OR_CREATE:a = { v = 4 }\nINJECT_OR_CREATE:e = { q = 2 }",
        )
        expected = {
            "a": ("=", {"x": ("=", "1"), "z": ("=", "2"), "v": ("=", "4")}),
            "b": ("=", {"w": ("=", "3")}),
            "e": ("=", {"q": ("=", "2")}),
        }
        self.assertEqual(self._parse(*files), expected)
        # ModState's flow: the mod file keeps its prefixes, then merge_data.
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for i, text in enumerate(files):
                paths.append(os.path.join(tmp, f"{i}.txt"))
                with open(paths[-1], "w", encoding="utf-8") as f:
                    f.write(text)
            base = ParadoxFileParser()
            base.parse_file(paths[0])
            mod = ParadoxFileParser()
            mod.parse_file(paths[1], apply_directives=False)
            self.assertIn("TRY_REPLACE:b", mod.data)
            base.merge_data(mod.data)
        self.assertEqual(base.data, expected)

    def test_try_directives_inside_an_inject_block(self):
        data = self._parse(
            "a = { m = { x = 1 } }",
            "INJECT:a = { m = { TRY_REPLACE:x = 5 TRY_INJECT:y = 2 } }",
        )
        self.assertEqual(data, {"a": ("=", {"m": ("=", {"x": ("=", "5")})})})

    def test_normalization_reaches_a_fixpoint(self):
        # A list holding a repeated-key block folds in two passes; the old
        # one-pass-per-later-file normalization left its shape depending on
        # how many files loaded after it.
        parser = ParadoxFileParser()
        nested = [[{"a": ("=", "1")}, {"a": ("=", "2")}]]
        self.assertEqual(parser._normalize_data(nested), [{"a": [("=", "1"), ("=", "2")]}])
        self.assertEqual(parser._normalize_fully(nested), {"a": [("=", "1"), ("=", "2")]})
        alone = self._parse("x = { { a = 1 a = 2 } }")
        followed = self._parse("x = { { a = 1 a = 2 } }", "y = 1", "z = 1")
        self.assertEqual(alone["x"], followed["x"])
        self.assertEqual(alone["x"], ("=", {"a": [("=", "1"), ("=", "2")]}))

    def test_parse_is_linear_time(self):
        # 5,000 entities / 100k tokens: ~0.05 s here, ~46 s with the old
        # quadratic parser. The bound only catches a return to quadratic.
        import time
        body = "\n".join(
            f"e_{i} = {{ a = {{ b = 1 c = {{ x y }} }} d = 2 }}" for i in range(5000)
        )
        start = time.perf_counter()
        data = self._parse(body)
        self.assertLess(time.perf_counter() - start, 10)
        self.assertEqual(len(data), 5000)
        self.assertEqual(data["e_4999"][1]["a"][1]["c"], ("=", ["x", "y"]))

if __name__ == "__main__":
    unittest.main()
