"""`scripts/analysis/check_loc_style.py`: its rules, its exceptions and its ratchet."""
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import scripts.analysis.check_loc_style as cls
import scripts.analysis.vale_rules as vr


def rules(value):
    return [rule for rule, _ in cls.lint_value(value)]


class RuleTests(unittest.TestCase):
    def test_each_rule_fires(self):
        cases = {
            "Banks sit on mountains of reserves.": "stock-metaphor",
            "The accounts are harrowing.": "verdict-word",
            "A comprehensive review followed.": "ai-word",
            "It stands as the center of the world.": "ai-phrase",
            "They fight in them, not just travel in them.": "neg-parallel",
            "This is not justice - this is theft.": "spaced-hyphen",
            "And so it goes...": "ellipsis-end",
            r"A list:\nOne.\n": "trailing-newline",
        }
        for value, rule in cases.items():
            self.assertIn(rule, rules(value), value)

    def test_plain_text_passes(self):
        for value in (
            "We have settled a border dispute with a neighbor.",
            "The loan and a tenth more, over five years.",
            r"Its ties rise #v 2#! a month.\nAt full ties it asks to join.",
            "A key industry in the realm.",  # ordinary game vocabulary
            "A well-known figure, 10-15 years on.",  # hyphens that are not dashes
        ):
            self.assertEqual(rules(value), [], value)

    def test_a_minus_sign_after_a_colour_code_is_not_a_dash(self):
        # #1803: `#R -[value]%#!` read as " X - X " once the markup was stripped.
        for value in ("It loses #R -[GetPlayer.MakeScope.ScriptValue('x')|0]%#! of its throughput.",
                      "Throughput #R -5%#! here.", "Upkeep #G -$te_amount$#! a week."):
            self.assertEqual(rules(value), [], value)
        # A real dash in coloured text, or after it, is still one.
        self.assertIn("spaced-hyphen", rules("It costs #R 5%#! a week - and the rest goes."))
        self.assertIn("spaced-hyphen", rules("#R Fines rise - and fall#!."))

    def test_markup_is_not_prose(self):
        self.assertEqual(rules("[GetStaticModifier('comprehensive_review').GetDesc] applies."), [])
        self.assertEqual(rules("$unprecedented_growth$ is in force."), [])

    def test_every_rule_has_a_pattern_and_a_message(self):
        self.assertEqual(set(cls.RULES), set(cls._PATTERNS) | set(cls._SCOPED))
        self.assertFalse(set(cls._PATTERNS) & set(cls._SCOPED))
        self.assertFalse(set(cls.RULES) & set(cls.REPORT_RULES))
        self.assertEqual({rule for rule, _ in cls.report_hits(
            "x_tt", "It pays; it waits. " + " ".join(["and it or they if their so its them it"] * 4) + ".",
            "te_x_l_english.yml")}, set(cls.REPORT_RULES))


def _scan_one(body):
    """[(rule, key)] of a sample loc file, in a temporary folder."""
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "te_sample_l_english.yml").write_text("﻿l_english:\n" + body, encoding="utf-8")
        return sorted((rule, key) for rule, key, *_ in cls.scan(Path(tmp)))


class TooltipRuleTests(unittest.TestCase):
    """The owner's note of 2026-12-04 (docs/guides/tooltip_style_guide.md): checked both ways, offenders that must
    fail and legitimate text that must pass, as the repo asks of a protective check."""

    FRONTED_OFFENDERS = (
        "Moderate or Militant, it rallies for its [concept_political_movement].",
        "An organization with this aim wants members. Armed, it attacks a state or sabotages a firm.",
        r"Its open body is closed.\nUnderground, it works through secret cells.",
        "Broken, its Favor falls by #v 5#! and its Grievance rises.",
        "Docked, its supply refills each month.",
        r"Terms:\n#bold Vetoed#!, it founds no court.",
        "Moderate, Militant or Armed, they rally.",
        "[concept_a] or [concept_b], it rallies.",
    )
    FRONTED_LEGITIMATE = (
        "When at Moderate or Militant, the organization rallies for its movement.",
        "While Armed, the organization attacks a state or sabotages a firm.",
        "If banned or Militant, the organization goes underground.",
        "Otherwise, it rallies.", "However, it costs more.", "Therefore, the firm pays twice.",
        "Politically, they lean left.", "Each month, it rises #v 2#!.", "In [GetName], it pays more.",
        "[GetName], it seems, has won.", "On the Moon, they build domes.", "Moderate organizations rally.",
        "Reach, its freedom from the world price, is the largest of three.", "The firm, it is said, pays.",
    )

    def test_fronted_fragment_both_ways(self):
        for i, value in enumerate(self.FRONTED_OFFENDERS):
            self.assertIn(("fronted-fragment", f"x_{i}_tt"), _scan_one(f' x_{i}_tt:0 "{value}"\n'), value)
        for i, value in enumerate(self.FRONTED_LEGITIMATE):
            self.assertNotIn(("fronted-fragment", f"x_{i}_tt"), _scan_one(f' x_{i}_tt:0 "{value}"\n'), value)

    def test_fronted_fragment_is_for_text_that_explains(self):
        """A concept or a tooltip, not an event's narrative or an option, which is the ruler speaking."""
        found = _scan_one(
            ' concept_x_desc:0 "Armed, it attacks."\n'
            ' x_modifier_desc:0 "Armed, it attacks."\n'
            ' sample.1.d:0 "Armed, it attacks."\n'
            ' sample.1.f:0 "Armed, it attacks."\n'
            ' sample.1.a:0 "Free or not, they must return."\n'
        )
        self.assertEqual([k for r, k in found if r == "fronted-fragment"], ["concept_x_desc", "x_modifier_desc"])

    RELATIVE_OFFENDERS = (
        "The same ceilings are as much lower.", "Its Connections grow half again as fast.", "Half as much again.",
        "Minting adds a fifth again.", "The levy cuts #v 50%#! more.", "Each step adds 5% more of it.",
        "and as many more for each colony.", "It reduces 20% more.", "It costs as much again.",
    )
    RELATIVE_LEGITIMATE = (
        "Military goods cost 5% more.", "Reduced by half.", "Raised to twice the base.",
        "10% more at a Gini of 0.65.", "Each step adds 5% to the pull.", "It cuts the cost by 50%.",
        "It loses half as many.", "It adds 1 more slot.", "Taxes rise 20% more slowly.", "Each ceiling is 20 lower.",
        "Its Connections grow 50% faster.", "Once again, the firm pays.",
    )

    def test_relative_figure_both_ways(self):
        for i, value in enumerate(self.RELATIVE_OFFENDERS):
            self.assertIn(("relative-figure", f"x_{i}_tt"), _scan_one(f' x_{i}_tt:0 "{value}"\n'), value)
        for i, value in enumerate(self.RELATIVE_LEGITIMATE):
            self.assertNotIn(("relative-figure", f"x_{i}_tt"), _scan_one(f' x_{i}_tt:0 "{value}"\n'), value)

    COLON_OFFENDERS = (
        "What an actor's [concept_privilege]s have built: each one's weight times its tenure.",
        "The yearly interest on your government's debt: the market yield, less the inflation that erodes it.",
        "What your currency is worth to foreigners, in real terms: 100 is par.",
        "A firm's own money, kept back from its [concept_cartel]: it pays dividends from it.",
        "How full a country's Nexuses are: the share of their places taken.",
    )
    COLON_LEGITIMATE = (
        "Entrenchment measures how firmly an actor's privileges are rooted: each one adds its weight.",
        r"A State is Isolated if all of these hold:\n• It has no land link.\n• It has no port link.",
        r"Conditions:#!\n• It has no land link.",
        "Hold is a firm's share of what its home market consumes: a tenth of it.",
        "An approval depends on two main factors: how much comes from wages and how well they live.",
        "A measure of your capabilities in three areas: naval, land and air.",
        "The organization grows slowly each month while its movement stays small and its dues stay low: it waits.",
        "A firm's money.\nCash: 5",
    )
    FRACTION_OFFENDERS = (
        "The treasury takes a quarter of the rents.", "Each step adds a third more.",
        "It keeps two thirds of its earnings.", "The levy costs a tenth of GDP.", "Three quarters of its pops leave.",
        "Each ceiling is a fifth lower.", "The firm presses a quarter less hard.", "It pays one fifth of the sum.",
    )
    FRACTION_LEGITIMATE = (
        "The treasury takes 25% of the rents.", "The levy costs half of GDP.", "Prices double.",
        "Each quarter, the firm pays.", "The grant lasts two quarters.", "At the end of the third year, the firm pays.",
        "It takes a third option.", "The firm pays once a quarter, and its rival does not.",
        "In the first quarter of the year, the firm pays.",
    )

    @staticmethod
    def _block(words_in_it, tail=""):
        return " ".join(["word"] * words_in_it) + "." + tail

    def test_wall_of_text_both_ways(self):
        limit = cls.WALL_OF_TEXT_WORDS
        self.assertIn(("wall-of-text", "concept_x_desc"),
                      _scan_one(f' concept_x_desc:0 "{self._block(limit + 1)}"\n'))
        for body in (
            f' concept_x_desc:0 "{self._block(limit)}"\n',                              # at the limit
            f' concept_x_desc:0 "{self._block(limit + 1, chr(92) + "n")} More."\n',      # a line break splits it
            f' concept_x_desc:0 "{self._block(limit // 2, chr(92) + "n" + chr(92) + "n")}{self._block(limit)}"\n',
            f' x_tt:0 "{self._block(limit + 1)}"\n',                                      # a tooltip is not a concept
            f' sample.1.d:0 "{self._block(limit + 1)}"\n',                               # nor an event's narrative
        ):
            self.assertNotIn("wall-of-text", [r for r, _ in _scan_one(body)], body)

    def test_colon_opener_both_ways(self):
        for i, value in enumerate(self.COLON_OFFENDERS):
            self.assertIn(("colon-opener", f"concept_x{i}_desc"), _scan_one(f' concept_x{i}_desc:0 "{value}"\n'), value)
        for i, value in enumerate(self.COLON_LEGITIMATE):
            self.assertNotIn(("colon-opener", f"concept_x{i}_desc"), _scan_one(f' concept_x{i}_desc:0 "{value}"\n'),
                             value)
        # The rule is about a concept's opening, not a "Label: value" line in a tooltip.
        self.assertNotIn("colon-opener", [r for r, _ in _scan_one(' x_tt:0 "What it is worth: 5"\n')])

    def test_spelled_fraction_both_ways(self):
        for i, value in enumerate(self.FRACTION_OFFENDERS):
            self.assertIn(("spelled-fraction", f"x_{i}_tt"), _scan_one(f' x_{i}_tt:0 "{value}"\n'), value)
        for i, value in enumerate(self.FRACTION_LEGITIMATE):
            self.assertNotIn(("spelled-fraction", f"x_{i}_tt"), _scan_one(f' x_{i}_tt:0 "{value}"\n'), value)
        # An event's narrative may say "a third of the army"; rules text gives the figure.
        self.assertEqual([r for r, _ in _scan_one(' sample.1.d:0 "A third of the army deserted."\n')], [])
        self.assertIn(("spelled-fraction", "x_tt"), _scan_one(' x_tt:0 "A third of the army deserts."\n'))

    # The most of vanilla's own text that each rule may fire on (a rate of the texts it looks at), with the rate
    # measured on 1.15.3 beside it. A threshold that drifts from vanilla fails here, and is moved with the rate.
    VANILLA_CEILING = {
        "wall-of-text": 0.025,       # 12 of 627 concepts (1.9%)
        "colon-opener": 0.002,       # none
        "spelled-fraction": 0.0001,  # 1 text of 100,972
    }

    def test_concept_and_figure_rules_stay_near_vanilla(self):
        from scripts.analysis.loc_corpus import vanilla_texts
        texts = vanilla_texts()
        for rule, ceiling in self.VANILLA_CEILING.items():
            _, wants_key, pattern = cls._SCOPED[rule]
            pool = [t for t in texts if wants_key(t.key, t.file)]
            hits = [t.key for t in pool if pattern.search(t.prose)]
            self.assertGreater(len(pool), 500, rule)
            self.assertLessEqual(len(hits) / len(pool), ceiling,
                                 f"{rule}: {len(hits)} of {len(pool)} vanilla texts, e.g. {hits[:3]}")

    def test_gate_rules_quiet_on_vanilla(self):
        """Vanilla's text that explains a rule (26,000 values) has none of the habits these two rules fail on."""
        from scripts.analysis.loc_corpus import vanilla_texts
        hits = [(rule, t.key) for t in vanilla_texts() if cls._explaining_text(t.key, t.file)
                for rule in ("fronted-fragment", "relative-figure") if cls._SCOPED[rule][2].search(t.prose)]
        self.assertEqual(hits, [])

    def test_report_rules(self):
        def hits(value, key="x_tt"):
            return {rule for rule, _ in cls.report_hits(key, value, "te_x_l_english.yml")}
        self.assertEqual(hits("The organization rallies. Therefore, its members march."), set())
        self.assertEqual(hits("It rises 2 a month; it falls 1."), {"semicolon"})
        self.assertEqual(hits(" ".join(["word"] * (cls.LONG_SENTENCE_WORDS + 1)) + "."), {"long-sentence"})
        self.assertEqual(hits(" ".join(["word"] * cls.LONG_SENTENCE_WORDS) + "."), set())
        self.assertEqual(hits("It wants it more if it is out, as it was when it began."), {"pronoun-pileup"})
        self.assertEqual(hits("If it is banned or militant and out of government, unless recognized, which ends."),
                         {"conjunction-pileup"})
        # An event's narrative, an option and a name are not rules text that explains.
        self.assertEqual(hits("We held; they ran.", key="sample.1.f"), set())
        self.assertEqual(hits("We hold; they run.", key="sample.1.a"), set())
        self.assertEqual(hits("Fuel; Food", key="x_label"), set())

    def test_report_rules_never_fail_and_show_on_changed_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            loc = Path(tmp)
            (loc / "te_sample_l_english.yml").write_text('﻿l_english:\n x_tt:0 "It rises; it falls."\n',
                                                         encoding="utf-8")
            baseline = loc / "baseline.txt"
            baseline.write_text("", encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out):
                code = cls.main(["--check", "--no-worth-a-look", "--loc-dir", str(loc), "--baseline", str(baseline)])
            self.assertEqual(code, 0, out.getvalue())
            self.assertEqual([(r, k) for r, k, *_ in cls.worth_a_look({"x_tt"}, loc)], [("semicolon", "x_tt")])
            self.assertEqual(cls.worth_a_look({"other_tt"}, loc), [])
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(cls.main(["--report", "--loc-dir", str(loc)]), 0)
            self.assertIn("x_tt: semicolon", out.getvalue())


class ScanTests(unittest.TestCase):
    def scan(self, body):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "te_sample_l_english.yml"
            path.write_text("﻿l_english:\n" + body, encoding="utf-8")
            return [(rule, key) for rule, key, *_ in cls.scan(Path(tmp))]

    def test_reviewed_line_and_headlines_and_test_benches(self):
        found = self.scan(
            ' a:0 "A robust hull."\n'
            ' b:0 "A robust hull." # REVIEWED 2026-11-09 (loc_style): the class name\n'
            ' c:0 "A robust hull." # REVIEWED 2026-11-09: another audit\'s comment\n'
            ' notification_headlines_x_desc:0 "It spreads... #!"\n'
            ' other_desc:0 "It spreads..."\n'
            ' te_debug_x:0 "A robust bench."\n'
        )
        self.assertEqual(found, [("ai-word", "a"), ("ai-word", "c"), ("ellipsis-end", "other_desc")])

    def test_a_reviewed_comment_can_name_its_rules(self):
        # The nightly review rules on one rule at a time: its comment must not clear the line's other findings.
        found = self.scan(
            ' a:0 "A robust hull - it holds." # REVIEWED 2026-12-01 (loc_style: ai-word): the class name\n'
            ' b:0 "A robust hull - it holds." # REVIEWED 2026-12-01 (loc_style: ai-word, spaced-hyphen): both meant\n'
            ' c:0 "A robust hull - it holds." # REVIEWED 2026-12-01 (loc_style): the whole line\n'
        )
        self.assertEqual(found, [("spaced-hyphen", "a")])

    def test_reviewed_for(self):
        self.assertTrue(cls.reviewed_for("# REVIEWED 2026-12-01 (loc_style): x", "ai-word"))
        self.assertTrue(cls.reviewed_for("# REVIEWED 2026-12-01 (loc_style: vale:AiTells.Dash): x", "vale:AiTells.Dash"))
        self.assertFalse(cls.reviewed_for("# REVIEWED 2026-12-01 (loc_style: vale:AiTells.Dash): x", "ai-word"))
        self.assertFalse(cls.reviewed_for("# REVIEWED 2026-12-01 (loc_style: ai-word):", "ai-word"))  # no why
        self.assertFalse(cls.reviewed_for("", "ai-word"))

    def test_technology_description_listing_its_unlocks(self):
        """Only a technology's own description, in the technology file, and only
        a sentence that opens on "Unlocks" (the panel lists the unlocks)."""
        body = (
            ' tech_a_desc:0 "We can catch the carbon. Unlocks the Carbon Removal Support policy."\n'
            ' tech_b_desc:0 "Unlocks Carbon Conversion Works."\n'
            ' tech_c_desc:0 "A fuel of great density. This unlocks new power for our ships."\n'
            ' tech_d:0 "Unlocks Everything"\n'
        )
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("te_technologies_l_english.yml", "te_sample_l_english.yml"):
                (Path(tmp) / name).write_text("\ufeffl_english:\n" + body, encoding="utf-8")
            found = [(rule, key, file) for rule, key, _, file, _ in cls.scan(Path(tmp))]
        self.assertEqual(found, [("tech-unlocks", "tech_a_desc", "te_technologies_l_english.yml"),
                                 ("tech-unlocks", "tech_b_desc", "te_technologies_l_english.yml")])

    def test_rules_text_says_except_and_gives_the_figure(self):
        """U5 of the play-test notes of 2026-12-03: in rules text, "but" meaning "except" and a figure given by its
        relation to another fail; an event's narrative (title, description, flavor) may keep them, an option may not."""
        body = (
            ' concept_a_desc:0 "Every ceiling but a cartel\'s starts at 40."\n'
            ' b_tt:0 "Its ceilings but a cartel\'s are 20 higher."\n'
            ' c_tt:0 "Favored: 20 higher. Restrained: ceilings as much lower."\n'
            ' d_tt:0 "Its Connections grow half again as fast."\n'
            ' e_tt:0 "Every ceiling except a cartel\'s is 20 higher, and the same ceilings are 20 lower."\n'
            ' f_tt:0 "It costs more, but a firm with Favor pays less."\n'
            ' sample.1.f:0 "The air pushes back half again as hard, but a man gets used to it."\n'
            ' sample.1.d:0 "By every measure but the law, it had won."\n'
            ' sample.1.a:0 "Every member but the target votes."\n'
        )
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "te_sample_l_english.yml").write_text("\ufeffl_english:\n" + body, encoding="utf-8")
            found = sorted((rule, key) for rule, key, *_ in cls.scan(Path(tmp))
                           if rule in ("but-except", "relative-figure"))
        self.assertEqual(found, [("but-except", "b_tt"), ("but-except", "concept_a_desc"),
                                 ("but-except", "sample.1.a"), ("relative-figure", "c_tt"),
                                 ("relative-figure", "d_tt")])

    def test_generated_and_unused_files_are_skipped(self):
        names = {p.name for p in cls.loc_files()}
        self.assertIn("te_events_l_english.yml", names)
        self.assertFalse([n for n in names if "generated" in n or "unused" in n])


class BaselineTests(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "baseline.txt"
            pairs = {("ai-word", "b.key"), ("ai-word", "a.key"), ("verdict-word", "a.key")}
            cls.write_baseline(pairs, path)
            self.assertEqual(cls.read_baseline(path), pairs)
            body = [line for line in path.read_text().splitlines() if not line.startswith("#")]
            self.assertEqual(body, sorted(body))

    def test_committed_baseline_matches_the_text(self):
        """Nothing new, and nothing stale: the same thing `--check` enforces."""
        current = {(rule, key) for rule, key, *_ in cls.scan()}
        baseline = cls.read_baseline()
        self.assertEqual(sorted(current - baseline), [], "new style findings: see check_loc_style.py --check")
        self.assertEqual(sorted(baseline - current), [], "stale baseline lines: run check_loc_style.py --update")


class ValeRuleTests(unittest.TestCase):
    """The vendored rules (loc_style_rules.json): a gate rule rides the ratchet, a report rule never fails."""

    BODY = ' x_events.1.d:0 "We rebuilt the port — and then the road."\n'

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.loc = self.tmp / "loc"
        self.loc.mkdir()
        self.baseline = self.tmp / "baseline.txt"
        self.baseline.write_text("", encoding="utf-8")

    def write_loc(self, body):
        (self.loc / "te_sample_l_english.yml").write_text("﻿l_english:\n" + body, encoding="utf-8")

    def table(self, state):
        table = vr.load_table()
        table["rules"]["AiTells.Dash"]["state"] = state
        path = self.tmp / "table.json"
        path.write_text(json.dumps(table), encoding="utf-8")
        return path

    def check(self, state, *extra):
        out = io.StringIO()
        with redirect_stdout(out):
            code = cls.main(["--check", "--loc-dir", str(self.loc), "--baseline", str(self.baseline),
                             "--table", str(self.table(state)), *extra])
        return code, out.getvalue()

    def test_gate_rule_joins_ratchet(self):
        self.write_loc(self.BODY)
        code, out = self.check("gate", "--no-worth-a-look")
        self.assertEqual(code, 1, out)
        self.assertIn("vale:AiTells.Dash", out)
        self.write_loc(self.BODY.rstrip("\n") + " # REVIEWED 2026-12-01 (loc_style): test\n")
        self.assertEqual(self.check("gate", "--no-worth-a-look")[0], 0)

    def test_report_rule_never_fails(self):
        self.write_loc(self.BODY)
        code, out = self.check("report", "--no-worth-a-look")
        self.assertEqual(code, 0, out)

    def test_worth_a_look_without_base(self):
        self.write_loc(self.BODY)
        self.assertIsNone(cls.changed_keys("no/such/ref", self.loc))
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("CI", None)
            code, out = self.check("report", "--base", "no/such/ref")
        self.assertEqual(code, 0)
        self.assertIn("worth a look: skipped", out)

    def test_worth_a_look_alone_prints_only_the_section(self):
        self.write_loc(self.BODY)
        out = io.StringIO()
        with redirect_stdout(out):
            code = cls.main(["--worth-a-look", "--base", "no/such/ref", "--loc-dir", str(self.loc),
                             "--baseline", str(self.baseline), "--table", str(self.table("report"))])
        self.assertEqual(code, 0)
        self.assertIn("worth a look: skipped", out.getvalue())
        self.assertNotIn("OK:", out.getvalue())

    def test_ci_env_skips_worth_a_look(self):
        self.write_loc(self.BODY)
        with mock.patch.dict(os.environ, {"CI": "1"}):
            code, out = self.check("report", "--base", "no/such/ref")
        self.assertNotIn("worth a look", out)

    def test_worth_a_look_lists_report_hits_on_changed_keys(self):
        repo = self.tmp / "repo"
        loc = repo / "localization" / "english"
        loc.mkdir(parents=True)
        path = loc / "te_sample_l_english.yml"

        def git(*args):
            subprocess.run(["git", "-c", "user.email=t@example.com", "-c", "user.name=t", *args],
                           cwd=repo, check=True, capture_output=True)

        git("init", "-q", "-b", "main")
        path.write_text('﻿l_english:\n x_events.1.d:0 "Old — text."\n x_events.2.d:0 "Kept — text."\n', encoding="utf-8")
        git("add", "-A")
        git("commit", "-q", "-m", "base")
        path.write_text('﻿l_english:\n x_events.1.d:0 "New — text."\n x_events.2.d:0 "Kept — text."\n x_events.3.d:0 "Added — text."\n',
                        encoding="utf-8")
        self.assertEqual(cls.changed_keys("main", loc), {"x_events.1.d", "x_events.3.d"})
        table = json.loads(self.table("report").read_text(encoding="utf-8"))
        hits = cls.worth_a_look({"x_events.1.d", "x_events.3.d"}, loc, table)
        self.assertEqual(sorted({(rule, key) for rule, key, *_ in hits}),
                         [("vale:AiTells.Dash", "x_events.1.d"), ("vale:AiTells.Dash", "x_events.3.d")])


if __name__ == "__main__":
    unittest.main()
