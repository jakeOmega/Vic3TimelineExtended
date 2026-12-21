"""Script values that localization or the GUI reads in the player's country scope
(`GetPlayer.MakeScope.ScriptValue('X')`) must not reach a `parent` read unguarded.

`parent` is a link of script containers only. Asked of a country, even as
`parent ?= { }`, it logs `Wrong scope for trigger: country, expected container`
each time the text is drawn: 2026-12-21, Leniency for Cooperation's concept read
te_pa_gen_pv_len_up_auth, whose te_pa_pv_len_auth_value asked `parent ?=` for the
network's country. A value a container actor and the player's text share keeps
its `parent` read under `te_pa_is_ca = yes` (te_pa_pv_bur_unit_value's shape).
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
_PARENT_READ = re.compile(r"(?<![\w.:])parent\s*\??=")
_GUARD = re.compile(r"\bte_pa_is_ca\s*=\s*yes\b")
_PLAYER_READ = re.compile(r"GetPlayer\.MakeScope\.ScriptValue\('(\w+)'")


def _values():
    """Each top-level script value's name and body, comments removed."""
    values = {}
    for path in sorted((ROOT / "common/script_values").glob("*.txt")):
        text = re.sub(r"#[^\n]*", "", path.read_text(encoding="utf-8-sig"))
        pos = 0
        head = re.compile(r"(?m)^(\w+)\s*=\s*")
        while (match := head.search(text, pos)) is not None:
            start = match.end()
            if text.startswith("{", start):
                depth, end = 0, start
                while end < len(text):
                    depth += {"{": 1, "}": -1}.get(text[end], 0)
                    if depth == 0:
                        break
                    end += 1
                values[match.group(1)] = text[start : end + 1]
                pos = end + 1
            else:
                newline = text.find("\n", start)
                values[match.group(1)] = text[start:newline]
                pos = newline if newline > 0 else len(text)
    return values


def _player_reads():
    names = set()
    for pattern in ("localization/english/*.yml", "gui/**/*.gui"):
        for path in ROOT.glob(pattern):
            names.update(_PLAYER_READ.findall(path.read_text(encoding="utf-8-sig", errors="replace")))
    return names


class PlayerScopeParentTest(unittest.TestCase):
    def test_no_unguarded_parent_read_from_the_players_scope(self):
        values = _values()
        reads = _player_reads()
        self.assertIn("te_pa_gen_pv_len_up_auth", reads)
        found = []
        for name in sorted(reads):
            seen, todo = set(), [name]
            while todo:
                value = todo.pop()
                if value in seen or value not in values:
                    continue
                seen.add(value)
                body = values[value]
                if _PARENT_READ.search(body) and not _GUARD.search(body):
                    found.append(f"{name} -> {value}")
                todo.extend(word for word in re.findall(r"\b[a-z_][a-z0-9_]*\b", body) if word in values)
        self.assertEqual(found, [], "a value the player's text reads asks `parent` of a country")


if __name__ == "__main__":
    unittest.main()
