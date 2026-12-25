"""docs/systems/switched_off.md lists what is built but off by default, and stays true.

A new system merges behind an `always = no` trigger or a game rule that starts off, and is easily forgotten there. So a
switch that is off and has no row in the doc fails here, and so does a row whose switch has gone on.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOC = "docs/systems/switched_off.md"

# Defaults that don't end in _enabled and still run their system. A new rule's default that is neither listed here nor
# named *_enabled counts as off.
RUNNING_DEFAULTS = {
    "free_construction_scaled_player_exemption",
    "space_race_colonies_full",
    "free_market_construction_no_retooling",
    "demographics_full",
    "te_principle_slots_eight",
    "assimilation_cultures_unrestricted",
}


def _text(path):
    return re.sub(r"#.*", "", path.read_text(encoding="utf-8-sig"))


def _files(folder):
    """The folder's hand-written files: a generator writes `always = no` arms by the hundred, and no switch."""
    return [p for p in sorted((ROOT / "common" / folder).glob("*.txt"))
            if not re.search(r"generated", p.name + p.read_text(encoding="utf-8-sig")[:400], re.I)]


def arm_patterns(texts):
    """What a parameterized call such as `te_pa_st_hidden_$KIND$ = yes` can name: an `always = no` trigger it reaches is
    one arm of a family, not a system's switch."""
    found = {m for text in texts for m in re.findall(r"(?<![\w$])\w*\$\w+\$[\w$]*(?=\s*=)", text)}
    parts = [re.split(r"\$\w+\$", name) for name in found]
    return [re.compile(r"\w+".join(map(re.escape, p))) for p in parts if len(p[0]) > 5]


def off_triggers(texts, arms):
    names = {n for t in texts for n in re.findall(r"^(\w+)\s*=\s*\{\s*always\s*=\s*no\s*\}", t, re.M)}
    return {n for n in names
            if re.search(r"_(?:on|enabled)$", n) or not any(a.fullmatch(n) for a in arms)}


def off_values(texts):
    return {n for t in texts for n in re.findall(r"^(\w+_(?:on|enabled))\s*=\s*0\s*$", t, re.M)}


def off_rules(texts):
    return {rule for t in texts
            for rule, default in re.findall(r"^(\w+)\s*=\s*\{\s*default\s*=\s*(\w+)", t, re.M)
            if not default.endswith("_enabled") and default not in RUNNING_DEFAULTS}


def listed(doc):
    """The names in backticks in each table's Switch column."""
    names, column = [], None
    for line in doc.splitlines():
        if not line.startswith("|"):
            column = None
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if column is None:
            column = cells.index("Switch")
        else:
            names += re.findall(r"`(\w+)`", cells[column])
    return names


class SwitchedOffInventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        triggers = [_text(p) for p in _files("scripted_triggers")]
        values = [_text(p) for p in _files("script_values")]
        callers = [_text(p) for folder in ("scripted_effects", "scripted_guis") for p in _files(folder)]
        cls.off = (off_triggers(triggers, arm_patterns(triggers + values + callers))
                   | off_values(values) | off_rules([_text(p) for p in _files("game_rules")]))
        cls.listed = listed((ROOT / DOC).read_text(encoding="utf-8"))

    def test_everything_off_is_listed(self):
        missing = sorted(self.off - set(self.listed))
        self.assertEqual(missing, [], f"off by default and not in {DOC}: add a row to the table it belongs in. A game "
                                      "rule whose default does run its system goes in RUNNING_DEFAULTS here instead.")

    def test_everything_listed_is_off(self):
        stale = sorted(set(self.listed) - self.off)
        self.assertEqual(stale, [], f"listed in {DOC} but no longer off, or renamed: take the row out")

    def test_each_switch_has_one_row(self):
        self.assertEqual(len(self.listed), len(set(self.listed)))


class Detection(unittest.TestCase):
    def test_a_switch_is_told_from_an_arm(self):
        text = ("te_new_on = {\n\talways = no\n}\nte_family_a = { always = no }\nte_lone_gate = { always = no }\n"
                "te_live_on = { always = yes }\nte_reader = {\n\tte_family_$KIND$ = yes\n}\n")
        self.assertEqual(off_triggers([text], arm_patterns([text])), {"te_new_on", "te_lone_gate"})

    def test_a_rule_that_starts_off(self):
        text = "a_rule = {\n\tdefault = a_disabled\n}\nb_rule = {\n\tdefault = b_enabled\n}\nc_rule = {\n\tdefault = c_basic\n}\n"
        self.assertEqual(off_rules([text]), {"a_rule", "c_rule"})

    def test_a_probe_value(self):
        self.assertEqual(off_values(["te_x_on = 0\nte_y_on = 1\nte_z_share = 0\n"]), {"te_x_on"})


if __name__ == "__main__":
    unittest.main()
