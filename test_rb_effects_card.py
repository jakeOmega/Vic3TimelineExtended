"""Regional Blocs: the page's "What It Does to Us" card (2026-12-11; the owner: "better show net effects on your
country"). What is pinned:

- every figure is read at the row's copy by te_rb_fx_read from the value its effect applies, and copied to the row;
- the two figures the card reads that the modifiers write as literals (te_rb_member_relief's tax capacity,
  te_rb_entitled_caucus's law enactment) equal their weights;
- the card sits on the bloc's page, and every line names loc that exists.

Run: .venv/bin/python -m pytest test_rb_effects_card.py -q
"""

import re
import unittest
from pathlib import Path

from test_rb_blocs import EFFECTS, top_level

ROOT = Path(__file__).resolve().parent
GUI = ROOT / "gui/te_pa_ca.gui"
MODIFIERS = ROOT / "common/static_modifiers/extra_modifiers.txt"
WEIGHTS = ROOT / "common/script_values/te_rb_weights_generated.txt"
FX = ("tax", "t_fis", "t_rcl", "t_mr", "t_fc", "t_rel", "gb", "up_auth", "up_bur", "money", "relief", "adm", "mig",
      "calm", "build", "law")


def loc_keys():
    keys = set()
    for p in (ROOT / "localization/english").glob("*.yml"):
        keys |= set(re.findall(r"(?m)^ ([\w.]+):\d* \"", p.read_text(encoding="utf-8-sig")))
    return keys


def modifier(name):
    text = MODIFIERS.read_text(encoding="utf-8-sig")
    return text[text.index(f"\n{name} = {{"):][:300]


def weight(name):
    return float(re.search(rf"(?m)^{name} = (-?[\d.]+)", WEIGHTS.read_text(encoding="utf-8-sig")).group(1))


class EffectsCardTest(unittest.TestCase):
    def setUp(self):
        self.effects = top_level(EFFECTS)

    def test_each_figure_is_read_and_copied(self):
        read = self.effects["te_rb_fx_read"]
        copy = self.effects["te_rb_ca_row_copy"]
        self.assertIn("scope:te_pa_sync_firm = { te_rb_fx_read = yes }", copy)
        for f in FX:
            with self.subTest(fx=f):
                self.assertIn(f"name = te_rb_fx_{f} ", read)
                self.assertIn(f"FROM = te_rb_fx_{f} TO = te_pa_r_rb_fx_{f} }}", copy)

    def test_the_literals_equal_their_weights(self):
        self.assertIn(f"state_tax_capacity_mult = {weight('te_rb_rel_tax'):g}", modifier("te_rb_member_relief"))
        self.assertIn(f"country_law_enactment_success_add = {weight('te_rb_ent_law'):g}",
                      modifier("te_rb_entitled_caucus"))

    def test_the_relief_is_each_blocs_own_part(self):
        coop = self.effects["te_rb_coop_one"]
        self.assertIn("name = te_rb_fx_rl ", coop)
        self.assertIn("local_var:te_rb_rl_mode", coop)
        self.assertIn("te_rb_rl_mode", self.effects["te_rb_drag_refresh"])

    def test_the_card_is_on_the_page_and_its_text_exists(self):
        gui = GUI.read_text(encoding="utf-8-sig")
        self.assertIn("te_pa_ca_page_rb_fx = {", gui)
        card = gui[gui.index("type te_pa_ca_page_rb_fx"):]
        card = card[:card.index("\n\t}\n")]
        keys = loc_keys()
        named = re.findall(r'(?:text|tooltip) = "(te_\w+)"', card)
        self.assertGreaterEqual(len(named), 18)
        for k in named + [f"te_pa_ca_rb_h_{h}_fx{s}" for h in ("rba", "rbd", "rbc", "rbg") for s in ("", "_tt")] + [
                "te_pa_ca_rb_mr_risk", "te_pa_ca_rb_mr_risk_tt"]:
            with self.subTest(key=k):
                self.assertIn(k, keys)


if __name__ == "__main__":
    unittest.main()
