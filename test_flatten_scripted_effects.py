"""The deploy step's flattening of one-caller scripted effects (scripts/flatten_scripted_effects.py).

The engine expands a scripted effect where it is called, so a deployed file in which a one-caller effect's body
stands where its call stood runs the same script. These tests hold the tool to that on small cases, and on the whole
mod: each file it rewrites must read, token for token, as the repo's file does once every flattened call is expanded
by a second, independent expander and every flattened definition is dropped. They also hold it to keeping line
numbers, so that a line the game's log names is the repo's line.
"""
import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "scripts"))

import flatten_scripted_effects as flat  # noqa: E402

_TOKEN = re.compile(r'"[^"\n]*"|[{}]|[<>!=]=?|\?=|[^\s{}=<>!?"]+')
_COMMENT = re.compile(r'"[^"\n]*"|#[^\n]*')
_PARAM = re.compile(r"\$([A-Za-z0-9_]+)(?:\|([^$]*))?\$")


def tokens(text: str) -> list[str]:
    text = _COMMENT.sub(lambda m: m.group(0) if m.group(0)[0] == '"' else "", text.lstrip("\ufeff"))
    return _TOKEN.findall(text)


def block_end(toks: list[str], i: int) -> int:
    """Index just past the `}` that closes the `{` at `toks[i]`."""
    depth = 0
    for j in range(i, len(toks)):
        depth += toks[j] == "{"
        depth -= toks[j] == "}"
        if depth == 0:
            return j + 1
    raise ValueError("unbalanced")


def top_level(toks: list[str]) -> dict[str, tuple[int, int]]:
    """name -> (start, end) token span of each top-level `name = { ... }`."""
    out, i = {}, 0
    while i < len(toks):
        if i + 2 < len(toks) and toks[i + 1] == "=" and toks[i + 2] == "{":
            end = block_end(toks, i + 2)
            out.setdefault(toks[i], (i, end))
            i = end
        else:
            i += 1
    return out


def expand(toks: list[str], bodies: dict[str, str]) -> list[str]:
    """`toks` with every call of a name in `bodies` replaced by that body's tokens, its `$PARAM$`s substituted from
    the call's `K = v` pairs, recursively."""
    out, i = [], 0
    while i < len(toks):
        tok = toks[i]
        if tok in bodies and i + 2 < len(toks) and toks[i + 1] == "=" and toks[i + 2] in ("yes", "{"):
            if toks[i + 2] == "yes":
                args, nxt = {}, i + 3
            else:
                end = block_end(toks, i + 2)
                inner = toks[i + 3:end - 1]
                args = {inner[k]: inner[k + 2] for k in range(0, len(inner), 3)}
                nxt = end
            body = _PARAM.sub(lambda m: args.get(m.group(1), m.group(2)), bodies[tok])
            out.extend(expand(tokens(body), bodies))
            i = nxt
        else:
            out.append(tok)
            i += 1
    return out


def body_text(text: str, name: str) -> str:
    """The raw text between the braces of `name`'s top-level definition."""
    masked = flat.mask(text)
    m = re.search(r"^" + re.escape(name) + r"\s*=\s*\{", masked, re.M)
    close = flat.close_brace(masked, m.end() - 1)
    return text[m.end():close]


def make_tree(root: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\ufeff" + text, encoding="utf-8")
    (root / "gui").mkdir(exist_ok=True)


class Small(unittest.TestCase):
    def run_tree(self, files):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_tree(root, files)
            f = flat.Flattener(root, into_effects_only=False)
            done, skipped = f.run()
            return f, done, skipped

    def test_a_plain_body_never_goes_into_a_parameterized_effect(self):
        f, done, skipped = self.run_tree({
            "common/scripted_effects/a.txt": (
                "plain = { add_x = 1 }\n"
                "takes_one = { add_y = $K$ }\n"
                "outer = { set_variable = { name = $NAME$ value = 1 } plain = yes takes_one = { K = $NAME$ } }\n"),
            "events/e.txt": "e.1 = { immediate = { outer = { NAME = a } outer = { NAME = b } } }\n",
        })
        # The engine expands `outer` once per argument set: `plain` written into it would be expanded twice where
        # it was read once. A parameterized callee is expanded per call either way.
        self.assertIn("parameterized", skipped["plain"])
        self.assertIn("takes_one", done)

    def test_only_into_effects_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_tree(root, {
                "common/scripted_effects/a.txt": "inner = { add_x = 1 }\nouter = { inner = yes }\n",
                "events/e.txt": "e.1 = { immediate = { outer = yes } }\n",
            })
            done, skipped = flat.Flattener(root).run()
        self.assertEqual(done, ["inner"])
        self.assertIn("not another effect", skipped["outer"])

    def test_what_a_companion_mod_calls_keeps_its_name(self):
        """In a laptop game of the 2026 start an effect it called was gone from the deployed main mod (2026-12-24)."""
        helpers = ("called", "called_with", "built_a", "noted", "free")
        _, done, skipped = self.run_tree({
            "common/scripted_effects/a.txt": (
                "".join(f"{name} = {{ add_x = 1 }}\n" for name in helpers)
                + "outer = { " + " ".join(f"{name} = yes" for name in helpers) + " }\n"),
            "companions/later/common/scripted_effects/b.txt":
                "b = { called = yes built_$K$ = yes } # noted = yes\n",
            "companions/later/events/b.txt": "b.1 = { immediate = { called_with = { K = 1 } } }\n",
            "companions/later/docs/b.txt": "free = yes\n",
        })
        self.assertEqual(["free", "noted"], done)
        self.assertIn("companion", skipped["called"])
        self.assertIn("companion", skipped["called_with"])
        self.assertIn("companion", skipped["built_a"])

    def test_a_long_body_keeps_its_lines(self):
        long_body = "\n".join(f"\tset_variable = {{ name = v{i} value = {i} }}" for i in range(60))
        f, done, _ = self.run_tree({
            "common/scripted_effects/a.txt": f"big = {{\n{long_body}\n}}\n",
            "events/e.txt": "e.1 = {\n\timmediate = {\n\t\tbig = yes\n\t}\n}\n",
        })
        self.assertEqual(done, ["big"])
        lines = f.files["events/e.txt"].split("\n")
        self.assertTrue(lines[2].endswith("# flattened: big"))
        self.assertTrue(all(len(line) <= flat.LONG_LINE for line in lines))
        self.assertEqual(tokens(f.files["events/e.txt"]), tokens("e.1 = { immediate = {" + long_body + "} }"))

    def test_one_caller_with_arguments_is_written_in_place_on_the_call_line(self):
        f, done, _ = self.run_tree({
            "common/scripted_effects/a.txt": (
                "# helper\n"
                "helper = {\n"
                "\tadd_modifier = { name = $NAME$ }  # a comment\n"
                "\tset_variable = { name = x value = $V|3$ }\n"
                "}\n"
                "kept = {\n"
                "\tdebug_log = \"kept\"\n"
                "}\n"),
            "events/e.txt": (
                "e.1 = {\n"
                "\timmediate = {\n"
                "\t\thelper = {\n"
                "\t\t\tNAME = te_mod\n"
                "\t\t}\n"
                "\t\tkept = yes\n"
                "\t\tkept = yes\n"
                "\t}\n"
                "}\n"),
        })
        self.assertEqual(done, ["helper"])
        event = f.files["events/e.txt"]
        self.assertEqual(event.split("\n")[2],
                         "\t\tadd_modifier = { name = te_mod } set_variable = { name = x value = 3 }")
        self.assertEqual(event.count("\n"), f.original["events/e.txt"].count("\n"))
        effects = f.files["common/scripted_effects/a.txt"]
        self.assertNotIn("helper =", effects)
        self.assertIn("kept = {", effects)
        self.assertEqual(effects.count("\n"), f.original["common/scripted_effects/a.txt"].count("\n"))

    def test_chains_flatten_into_the_outermost_caller(self):
        f, done, _ = self.run_tree({
            "common/scripted_effects/a.txt": "inner = { add_x = $K$ }\nouter = { inner = { K = $K$ } }\n",
            "events/e.txt": "e.1 = { immediate = { outer = { K = 7 } } }\n",
        })
        self.assertEqual(sorted(done), ["inner", "outer"])
        self.assertEqual(tokens(f.files["events/e.txt"]), tokens("e.1 = { immediate = { add_x = 7 } }"))

    def test_kept_cases(self):
        _, done, skipped = self.run_tree({
            "common/scripted_effects/a.txt": (
                "twice = { a = yes }\n"
                "built_one = { a = yes }\n"
                "passed = { a = yes }\n"
                "missing = { a = $P$ }\n"
                "cond = { [[P] a = $P$ ] }\n"
                "loop = { loop = yes }\n"
                "dispatch = { built_$K$ = yes }\n"),
            "events/e.txt": (
                "e.1 = { immediate = {\n"
                "\ttwice = yes\n\ttwice = yes\n"
                "\tdispatch = { K = one }\n"
                "\tsome_effect = { EFFECT = passed }\n"
                "\tmissing = yes\n"
                "\tcond = { P = 1 }\n"
                "} }\n"),
        })
        # `dispatch` itself has one caller: its call becomes `built_one = yes`, as the engine would expand it.
        self.assertEqual(done, ["dispatch"])
        self.assertIn("references", skipped["twice"])
        self.assertIn("built name", skipped["built_one"])
        self.assertIn("not called", skipped["passed"])
        self.assertIn("passes no P", skipped["missing"])
        self.assertIn("[[", skipped["cond"])
        self.assertIn("recursive", skipped["loop"])


class WholeMod(unittest.TestCase):
    """The real mod: every file the tool rewrites is the repo's file with each flattened call expanded."""

    @classmethod
    def setUpClass(cls):
        cls.f = flat.Flattener()
        cls.before = cls.f.definitions()
        cls.done, cls.skipped = cls.f.run()
        cls.bodies = {name: body_text(cls.f.original[cls.before[name]], name) for name in cls.done}

    @classmethod
    def tearDownClass(cls):
        cls.f = cls.bodies = None

    def test_it_flattens_a_large_share(self):
        # 1,174 of 5,391 on 2026-12-21 (into other effects only). A big drop means a refusal has started catching ordinary helpers.
        self.assertGreater(len(self.done), 1000)

    def test_each_changed_file_is_the_expansion_of_the_repo_file(self):
        gone = set(self.done)
        for rel in self.f.changed():
            with self.subTest(rel=rel):
                src = tokens(self.f.original[rel])
                spans = top_level(src)
                # Drop the flattened definitions, then expand what is left.
                drop = sorted((spans[n] for n in gone if n in spans and self.before.get(n) == rel), reverse=True)
                for a, b in drop:
                    del src[a:b]
                self.assertEqual(expand(src, self.bodies), tokens(self.f.files[rel]))

    def test_no_file_loses_lines(self):
        # A body on one line keeps its call's lines and a definition becomes blank lines; a long body adds lines.
        for rel in self.f.changed():
            with self.subTest(rel=rel):
                self.assertGreaterEqual(self.f.files[rel].count("\n"), self.f.original[rel].count("\n"))

    def test_bodies_go_only_into_other_effects(self):
        for rel in self.f.changed():
            self.assertEqual(Path(rel).parent, flat.EFFECTS_DIR, rel)

    def test_no_line_grows_past_the_longest_the_repo_has_or_the_cap(self):
        longest = max(len(line) for text in self.f.original.values() for line in text.split("\n"))
        for rel in self.f.changed():
            for number, line in enumerate(self.f.files[rel].split("\n"), 1):
                if len(line) > flat.LONG_LINE:
                    self.assertLessEqual(len(line), longest, f"{rel}:{number}")

    def test_no_flattened_name_is_called_by_a_companion_mod(self):
        """Read here with a plain pattern, not the tool's own reading of the companions (none in some checkouts)."""
        gone = set(self.done)
        for path in sorted((REPO / "companions").glob("*/*/**/*.txt")):
            if path.relative_to(REPO).parts[2] in ("common", "events"):
                called = set(re.findall(r"\b(\w+)\s*=\s*(?:yes\b|\{)",
                                        re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))))
                self.assertEqual(set(), gone & called, path)

    def test_what_a_companion_uses_is_in_keep(self):
        """Its players' main mod may be built from a checkout that doesn't hold the companion."""
        self.assertEqual([], [n for n, why in self.skipped.items() if why == flat.COMPANION],
                         "add these to KEEP in scripts/flatten_scripted_effects.py, on main too")

    def test_every_kept_name_is_an_effect(self):
        self.assertEqual(set(), flat.KEEP - set(self.before))

    def test_no_flattened_name_is_left_in_the_deployed_script(self):
        for rel in self.f.changed():
            masked = flat.mask(self.f.files[rel])
            for name in self.done:
                if name in masked:
                    self.assertEqual(flat.occurrences(masked, name), [], f"{name} still named in {rel}")


if __name__ == "__main__":
    unittest.main()
