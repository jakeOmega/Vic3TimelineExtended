"""`scripts/analysis/vale_rules.py`: Vale rules as Python regex, checked on the packages' own fixtures."""
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

import scripts.analysis.loc_corpus as lc
import scripts.analysis.vale_rules as vr

STYLES = vr.STYLES_DIR

# Fixture cases where the package's own fixture expects what Vale itself would not do, by rule:
# (why, how many cases). Vale wraps tokens as `\b(?:...)\b` and is case-sensitive without
# `ignorecase` (internal/check/definition.go, wordTemplate), and so is this port. The package's
# repository runs no test of its fixtures. A count that changes means the port or the package did.
KNOWN_UPSTREAM_MISMATCHES = {
    "signs-of-ai-writing.KnowledgeCutoff": ("lowercase tokens, no ignorecase: 'As of my last update' is missed", 6),
    "signs-of-ai-writing.Placeholders": ("'\\[YEAR\\]' inside \\b...\\b cannot match after a space", 9),
    "signs-of-ai-writing.ChatbotCommunication": ("'Of course!' inside \\b...\\b cannot match before a space", 2),
    "signs-of-ai-writing.CitationArtifacts": ("a bare '↩' with no digit or brackets matches no token", 1),
    "signs-of-ai-writing.Vocabulary": ("lowercase 'delving', no ignorecase: 'Delving' is missed", 1),
    "signs-of-ai-writing.Symbolism": ("'(stands|serves) as' matches the 'director of operations' case", 1),
}


def rule_names(rules, text):
    return {m.rule for rule in rules.values() for m in rule.find(text, raw=text)}


class FixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules, cls.unsupported = vr.load_all(STYLES)

    def test_every_vendored_rule_loads_or_is_off(self):
        # Every rule file SOURCE.json lists loads, or (upstream syntax Python can't compile) is switched off in
        # the table: the monthly sync takes such a rule in as `off` rather than failing CI.
        vendored = sum(len(json.loads((p / "SOURCE.json").read_text(encoding="utf-8"))["files"])
                       for p in STYLES.iterdir() if (p / "SOURCE.json").exists())
        self.assertEqual(len(self.rules) + len(self.unsupported), vendored)
        table = vr.load_table()["rules"]
        for item in self.unsupported:
            self.assertEqual(table.get(item.name, {}).get("state"), "off", f"{item.name}: {item.reason}")

    def test_aitells_fixtures(self):
        mismatches = []
        for line in (STYLES / "AiTells" / "fixtures" / "fixtures.jsonl").read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            case = json.loads(line)
            found = rule_names(self.rules, case["text"])
            want, avoid = case.get("must_flag"), case.get("must_not_flag")
            if want and want in self.rules and want not in found:
                mismatches.append((case["id"], "missed", want))
            if avoid and avoid in self.rules and avoid in found:
                mismatches.append((case["id"], "flagged", avoid))
        self.assertEqual(mismatches, [])

    def test_signs_fixtures(self):
        per_rule = {}
        for test_md in sorted((STYLES / "signs-of-ai-writing" / "fixtures").glob("*/test.md")):
            rule = self.rules[f"signs-of-ai-writing.{test_md.parent.name}"]
            sections = {"flag": [], "avoid": []}
            section = None
            for para in re.split(r"\n\s*\n", test_md.read_text(encoding="utf-8")):
                para = para.strip()
                if para.startswith("## "):
                    section = "flag" if "Should Flag" in para else "avoid" if "Should NOT Flag" in para else None
                elif para and not para.startswith("#") and section:
                    sections[section].append(para)
            if rule.extends == "occurrence":
                # A count over the text: the cases flag together, never one paragraph alone.
                cases = [("flag", "\n\n".join(sections["flag"]))] + [("avoid", p) for p in sections["avoid"]]
            else:
                cases = [(s, p) for s in ("flag", "avoid") for p in sections[s]]
            for section, para in cases:
                if (section == "flag") != bool(rule.find(para, raw=para)):
                    per_rule.setdefault(rule.name, []).append(para[:60])
        counts = {name: len(paras) for name, paras in per_rule.items()}
        expected = {name: count for name, (_, count) in KNOWN_UPSTREAM_MISMATCHES.items()}
        self.assertEqual(counts, expected, per_rule)


class SemanticsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    def rule(self, text, name="Test"):
        path = self.tmp / "Pkg" / "rules" / f"{name}.yml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return vr.load_rule(path, "Pkg")

    def test_go_only_regex_is_unsupported(self):
        bad = self.rule("extends: existence\nmessage: x\nlevel: error\ntokens: ['\\p{Lu}\\w+']\n", "Bad")
        self.assertIsInstance(bad, vr.Unsupported)
        self.rule("extends: existence\nmessage: x\nlevel: error\ntokens: [delve]\n", "Good")
        rules, unsupported = vr.load_all(self.tmp)
        self.assertEqual(list(rules), ["Pkg.Good"])
        self.assertEqual([u.name for u in unsupported], ["Pkg.Bad"])

    def test_other_extends_is_unsupported(self):
        self.assertIsInstance(self.rule("extends: sequence\nmessage: x\nlevel: error\n"), vr.Unsupported)

    def test_markup_never_matches(self):
        rule = self.rule("extends: existence\nmessage: x\nlevel: error\nignorecase: true\ntokens: [delve]\n")
        raw = r"[GetName.delve] $delve_key$ #b x#!"
        self.assertEqual(rule.find(lc.prose(raw), raw=raw), [])
        self.assertEqual(len(rule.find(lc.prose("We delve."), raw="We delve.")), 1)

    def test_word_boundaries_unless_nonword(self):
        bounded = self.rule("extends: existence\nmessage: x\nlevel: error\ntokens: [key]\n", "B")
        self.assertEqual(bounded.find("monkeys"), [])
        loose = self.rule("extends: existence\nmessage: x\nlevel: error\nnonword: true\ntokens: [key]\n", "L")
        self.assertEqual(len(loose.find("monkeys")), 1)

    def test_exceptions_skip_whole_matches(self):
        rule = self.rule("extends: existence\nmessage: x\nlevel: error\nignorecase: true\n"
                         "tokens: ['\\w+ly']\nexceptions: [only, early]\n")
        self.assertEqual([m.text for m in rule.find("Only early birds truly sing")], ["truly"])

    def test_raw_and_tokens_concatenate(self):
        # Vale's makeRegexp: raw first, then the tokens inside \b(?:...)\b (signs-of-ai-writing.Passive).
        rule = self.rule("extends: existence\nmessage: x\nlevel: error\nignorecase: true\n"
                         "raw: ['\\b(?:is|was)\\s+']\ntokens: [built, made]\n")
        self.assertEqual(rule.find("It was a cold day."), [])
        self.assertEqual([m.text for m in rule.find("It was built in a day.")], ["was built"])

    def test_append_puts_raw_after_tokens(self):
        rule = self.rule("extends: existence\nmessage: x\nlevel: error\nappend: true\n"
                         "raw: ['\\s+by\\b']\ntokens: [built]\n")
        self.assertEqual(rule.find("It was built in a day."), [])
        self.assertEqual([m.text for m in rule.find("It was built by hand.")], ["built by"])

    def test_vendored_passive_needs_its_participle(self):
        passive = vr.load_all(STYLES)[0]["signs-of-ai-writing.Passive"]
        self.assertEqual(passive.find("It was a cold day."), [])

    def test_occurrence_max(self):
        rule = self.rule("extends: occurrence\nmessage: x\nlevel: warning\nignorecase: true\nmax: 2\n"
                         "token: '\\b(?:perhaps|arguably|possibly)\\b'\n")
        self.assertEqual(len(rule.find("Perhaps. Arguably. Possibly.")), 1)
        self.assertEqual(rule.find("Perhaps. Arguably."), [])

    def test_paragraph_scope_reads_escaped_breaks(self):
        rule = self.rule("extends: existence\nmessage: x\nlevel: error\nscope: paragraph\nignorecase: true\n"
                         "raw: ['\\bfirst\\b[\\s\\S]*\\bsecond\\b']\n")
        self.assertEqual(len(rule.find(r"First, this. Second, that.")), 1)
        self.assertEqual(rule.find(r"First, this.\n\nSecond, that."), [])

    def test_raw_scope_reads_the_raw_value(self):
        rule = self.rule("extends: existence\nmessage: x\nlevel: error\nscope: raw\nnonword: true\ntokens: ['\\]\\(']\n")
        raw = "See [the page](x)."
        self.assertEqual(rule.find(lc.prose(raw)), [])
        self.assertEqual(len(rule.find(lc.prose(raw), raw=raw)), 1)


if __name__ == "__main__":
    unittest.main()
