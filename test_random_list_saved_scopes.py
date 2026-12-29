"""A scope saved inside a `random_list` branch is gone after the list
(docs/guides/scripting_best_practices.md, "A Scope Saved Inside a `random_list` Branch"): nothing reads one there."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SAVE = re.compile(r"\bsave_scope(?:_as\s*=|_value_as\s*=\s*\{\s*name\s*=)\s*(\w+)")
CALL = re.compile(r"\b(\w+)\s*=")
TOP = re.compile(r"(?m)^([\w.:\-]+)\s*=\s*\{")
RANDOM_LIST = re.compile(r"\brandom_list\s*=\s*\{")
BRACE = re.compile(r"[{}]")


def block_end(text, start):
    """The index after the brace that closes the one at `start`."""
    depth = 0
    for match in BRACE.finditer(text, start):
        depth += 1 if match.group() == "{" else -1
        if not depth:
            return match.end()
    return len(text)


def top_blocks(text):
    for match in TOP.finditer(text):
        yield match.group(1), match.start(), text[match.start():block_end(text, match.end() - 1)]


def saved_by(effects):
    """Each scripted effect's name to the scopes it saves, those of the effects it calls included."""
    done = {}

    def visit(name, path):
        if name in done:
            return done[name]
        if name in path:
            return set()
        body = effects[name]
        scopes = set(SAVE.findall(body))
        for called in set(CALL.findall(body)) & effects.keys():
            scopes |= visit(called, path | {name})
        done[name] = scopes
        return scopes

    for name in effects:
        visit(name, frozenset())
    return done


def lost_scopes(body, saves, loc=""):
    """(offset of the list, scope) for each scope a random_list in `body` saves that is read after the list, or in
    `loc`, and saved nowhere else in `body`."""
    found = []
    for match in RANDOM_LIST.finditer(body):
        end = block_end(body, match.end() - 1)
        inside, after = body[match.start():end], body[end:]
        scopes = set(SAVE.findall(inside))
        for called in set(CALL.findall(inside)) & saves.keys():
            scopes |= saves[called]
        outside = body[:match.start()] + after
        kept = set(SAVE.findall(outside))
        for called in set(CALL.findall(outside)) & saves.keys():
            kept |= saves[called]
        for scope in sorted(scopes - kept):
            if re.search(rf"\bscope:{scope}\b", after) or f"('{scope}')" in loc:
                found.append((match.start(), scope))
    return found


class RuleTest(unittest.TestCase):
    def test_a_read_after_the_list_is_found(self):
        body = "e = {\n random_list = { 1 = { make = yes } }\n scope:x = { a = 1 }\n}"
        self.assertEqual([s for _, s in lost_scopes(body, saved_by({"make": "make = { save_scope_as = x }"}))], ["x"])
        self.assertEqual([s for _, s in lost_scopes(
            "e = { random_list = { 1 = { save_scope_as = x } } }", {}, "[SCOPE.sCountry('x').GetName]")], ["x"])

    def test_a_value_saved_in_the_list_is_lost_too(self):
        body = "e = {\n random_list = { 1 = { save_scope_value_as = { name = x value = 1 } } }\n set_variable = { name = v value = scope:x }\n}"
        self.assertEqual([s for _, s in lost_scopes(body, {})], ["x"])

    def test_a_read_in_the_branch_or_a_second_save_is_not(self):
        self.assertEqual(lost_scopes("e = { random_list = { 1 = { save_scope_as = x scope:x = { a = 1 } } } }", {}), [])
        self.assertEqual(lost_scopes(
            "e = { random_list = { 1 = { save_scope_as = x } } if = { save_scope_as = x } scope:x = { a = 1 } }", {}), [])


class ModTest(unittest.TestCase):
    def test_no_scope_saved_in_a_random_list_is_read_after_it(self):
        texts = {}
        for folder in ("common", "events"):
            for path in sorted((ROOT / folder).rglob("*.txt")):
                texts[path.relative_to(ROOT).as_posix()] = re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))
        effects = {}
        for path, text in texts.items():
            if path.startswith("common/scripted_effects/"):
                effects.update((name, body) for name, _, body in top_blocks(text))
        saves = saved_by(effects)
        event_loc = {}
        for path in (ROOT / "localization/english").glob("*_l_english.yml"):
            for event, value in re.findall(r'(?m)^ (\w+\.\d+)\.\w+:\d* "(.*)', path.read_text(encoding="utf-8-sig")):
                event_loc[event] = event_loc.get(event, "") + value
        found = []
        for path, text in texts.items():
            if "random_list" not in text:
                continue
            for name, start, body in top_blocks(text):
                for offset, scope in lost_scopes(body, saves, event_loc.get(name, "")):
                    line = text.count("\n", 0, start + offset) + 1
                    found.append(f"{path}:{line}: {name}: scope:{scope}")
        self.assertEqual(found, [], "draw into a variable and save the scope below the list, or finish in the branch")


if __name__ == "__main__":
    unittest.main()
